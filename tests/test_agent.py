import json
import unittest
from pathlib import Path
from datasentinel.agent import investigate,approve,upstream,rank_runbooks

class AgentTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(Path("data/snapshots.json").read_text())
        self.books=json.loads(Path("data/runbooks.json").read_text())
    def test_grouping_and_no_execution(self):
        incidents=investigate(self.data,self.books)
        self.assertEqual(len(incidents),1)
        self.assertEqual(incidents[0]["root_hypothesis"],"raw_events")
        self.assertEqual(len(incidents[0]["evidence"]),3)
        self.assertFalse(incidents[0]["remediation_executed"])
    def test_approval_workflow(self):
        records=investigate(self.data,self.books)
        approved=approve(records,records[0]["incident_id"],"demo-reviewer")
        self.assertEqual(approved[0]["state"],"plan_approved")
        self.assertFalse(approved[0]["remediation_executed"])
        with self.assertRaises(ValueError):
            approve(approved,approved[0]["incident_id"],"reviewer")
    def test_cycle_safe(self):
        self.assertEqual(upstream("a",{"a":["b"],"b":["a"]}),["b"])
    def test_retrieval(self):
        ranked=rank_runbooks("schema drift missing columns",self.books)
        self.assertEqual(ranked[0]["id"],"RB-01")
        self.assertGreater(ranked[0]["score"],0)
    def test_unknown_approval(self):
        with self.assertRaises(ValueError):
            approve([], "unknown","reviewer")
if __name__=="__main__":
    unittest.main()
