import json, unittest
from server import Monitor, EVAL, ROWS, FEATURES, classify, MODEL
class TestMonitor(unittest.TestCase):
    def test_prediction(self):
        m=Monitor('demo'); values=ROWS[0][0]; payload={'device_id':'test','seq':0,**dict(zip(FEATURES,values))}
        self.assertTrue(m.ingest('asd/p09/test/telemetry',json.dumps(payload)))
        s=m.snapshot(); self.assertEqual(s['events'][0]['class'],classify(MODEL,values)[0]); self.assertEqual(s['total'],1)
        payload['seq']=3; m.ingest('test',json.dumps(payload)); self.assertEqual(m.snapshot()['devices'][0]['gaps'],2)
    def test_invalid(self):
        m=Monitor('mqtt'); self.assertFalse(m.ingest('test','bad')); self.assertFalse(m.ingest('test','{}')); self.assertEqual(m.snapshot()['invalid'],2)
    def test_evaluation(self):
        self.assertEqual(EVAL['test'],150); self.assertEqual(EVAL['matrix'],[[49,1,0],[0,50,0],[0,1,49]])
if __name__=='__main__': unittest.main()
