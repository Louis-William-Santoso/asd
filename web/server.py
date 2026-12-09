"""Local ASD dashboard. Demo uses original synthetic CSV; MQTT uses original classifier."""
import argparse, csv, json, math, os, statistics, sys, threading, time
from collections import Counter, deque
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parent
WEEK = ROOT.parent / 'week9'
sys.path.insert(0, str(WEEK))
from infer_mqtt import FEATURES, classify, rule_baseline, percentile
from train_centroid import read_rows, stratified_split, LABELS
MODEL = json.loads((WEEK/'model_centroid.json').read_text())
ROWS = read_rows(WEEK/'sensor_room.csv')
TRAIN, TEST = stratified_split(ROWS)
MATRIX = [[0]*3 for _ in range(3)]
for values, actual in TEST:
    MATRIX[LABELS.index(actual)][LABELS.index(classify(MODEL, values)[0])] += 1
EVAL = {'matrix': MATRIX, 'labels': LABELS, 'train':len(TRAIN), 'test':len(TEST), 'total':len(ROWS), 'accuracy':sum(MATRIX[i][i] for i in range(3))/len(TEST)}
class Monitor:
    def __init__(self, mode):
        self.mode=mode; self.lock=threading.Lock(); self.events=deque(maxlen=600); self.devices={}; self.counts=Counter(); self.total=0; self.invalid=0; self.link='demo' if mode=='demo' else 'connecting'; self.error=''; self.latencies=deque(maxlen=600); self.agreement=0
    def ingest(self, topic, payload, expected=None):
        start=time.perf_counter_ns()
        try:
            msg=json.loads(payload); values=[float(msg[k]) for k in FEATURES]
            if not all(math.isfinite(v) for v in values): raise ValueError('non-finite telemetry')
            device=msg['device_id']; seq=msg['seq']
            if not isinstance(device,str) or not device or len(device)>100 or not isinstance(seq,int) or isinstance(seq,bool) or seq<0: raise ValueError('invalid device/seq')
            predicted,margin=classify(MODEL,values); baseline=rule_baseline(values)
            elapsed=(time.perf_counter_ns()-start)/1e6
        except (ValueError, KeyError, TypeError, OverflowError):
            with self.lock: self.invalid+=1
            return False
        now=time.time()
        with self.lock:
            prev=self.devices.get(device,{}); last=prev.get('seq'); gaps=prev.get('gaps',0)
            if last is not None and seq>last: gaps+=max(0,seq-last-1)
            self.devices[device]={'id':device,'seq':seq,'gaps':gaps,'seen':now,'class':predicted,'topic':topic}
            self.total+=1; self.counts[predicted]+=1; self.agreement+=int(predicted==baseline); self.latencies.append(elapsed)
            self.events.append({'id':self.total,'time':datetime.fromtimestamp(now,timezone.utc).isoformat(),'device':device,'seq':seq,**dict(zip(FEATURES,values)),'class':predicted,'baseline':baseline,'margin':margin,'latency':elapsed,'expected':expected})
        return True
    def snapshot(self):
        with self.lock:
            now=time.time(); events=list(self.events); l=list(self.latencies)
            return {'mode':self.mode,'link':self.link,'error':self.error,'events':events,'devices':[{**d,'online':now-d['seen']<5} for d in self.devices.values()], 'total':self.total,'invalid':self.invalid,'counts':{k:self.counts[k] for k in LABELS},'agreement':self.agreement/self.total if self.total else None,'p50':statistics.median(l) if l else None,'p95':percentile(l,.95) if l else None,'evaluation':EVAL}
    def set_link(self,state,error=''):
        with self.lock: self.link=state; self.error=error

def demo(m):
    groups={k:[v for v,y in ROWS if y==k] for k in LABELS}
    seq=0
    def emit():
        nonlocal seq
        label=LABELS[(seq//10)%3]; values=groups[label][(seq//30*10+seq%10)%len(groups[label])]
        m.ingest('asd/p09/demo-esp32c3/telemetry',json.dumps({'device_id':'demo-esp32c3','seq':seq,'ts_ms':seq*1000,**dict(zip(FEATURES,values))}),label); seq+=1
    # Initial replay samples, not a real historical timeline.
    for _ in range(35): emit()
    while True:
        time.sleep(1); emit()

def mqtt(m,args):
    import paho.mqtt.client as paho
    client=paho.Client(paho.CallbackAPIVersion.VERSION2)
    if os.getenv('MQTT_USER'): client.username_pw_set(os.environ['MQTT_USER'],os.getenv('MQTT_PASS'))
    def on_connect(c,u,flags,reason,props):
        if reason.is_failure: m.set_link('error',str(reason))
        else: c.subscribe(args.topic); m.set_link('connected')
    def on_disconnect(c,u,flags,reason,props): m.set_link('disconnected',str(reason))
    def on_fail(c,u): m.set_link('connecting','Broker belum dapat dihubungi.')
    client.on_connect=on_connect; client.on_disconnect=on_disconnect; client.on_connect_fail=on_fail
    client.on_message=lambda c,u,msg:m.ingest(msg.topic,msg.payload)
    client.connect_async(args.mqtt_host,args.mqtt_port,60); client.loop_start(); return client

def main():
    p=argparse.ArgumentParser(); p.add_argument('--mode',choices=['demo','mqtt'],default='demo'); p.add_argument('--port',type=int,default=8000); p.add_argument('--mqtt-host',default=os.getenv('MQTT_HOST','127.0.0.1')); p.add_argument('--mqtt-port',type=int,default=1883); p.add_argument('--topic',default='asd/p09/+/telemetry'); args=p.parse_args()
    m=Monitor(args.mode); client=None
    if args.mode=='demo': threading.Thread(target=demo,args=(m,),daemon=True).start()
    else:
        try: client=mqtt(m,args)
        except ImportError: p.error('Mode MQTT membutuhkan: python -m pip install -r web/requirements.txt')
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT/'static'),**kw)
        def do_GET(self):
            if urlsplit(self.path).path=='/api/state':
                data=json.dumps(m.snapshot(),allow_nan=False).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
            else: super().do_GET()
        def log_message(self,*a): pass
    http=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    print(f'ASD Edge Monitor | {args.mode.upper()} | http://localhost:{args.port}',flush=True)
    try: http.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        http.server_close()
        if client: client.disconnect(); client.loop_stop()
if __name__=='__main__': main()
