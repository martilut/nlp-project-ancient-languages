from types import SimpleNamespace
import datetime as dt
import json
import unittest
import board


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.b=json.loads((board.DOCS/'initial.json').read_text())
        self.now=dt.datetime(2026,12,22,tzinfo=board.UTC)

    def act(self,action,owner='a',task='C1',approval=''):
        args=SimpleNamespace(action=action,task=task,note='test',agent=owner,
            approval=approval,link='https://github.com/'+board.REPO+'/pull/1',
            title='A proposal',area='Data',phase=1)
        board.change(self.b,args,owner,self.now)

    def test_lifecycle(self):
        self.act('claim')
        with self.assertRaises(ValueError): self.act('claim','b')
        with self.assertRaises(ValueError): self.act('release','b')
        self.act('renew')
        self.act('submit')
        with self.assertRaises(ValueError): self.act('accept')
        self.act('accept','b')
        self.assertEqual(self.b['work']['C1']['status'],'done')

    def test_reassign(self):
        self.act('claim')
        self.now+=dt.timedelta(hours=25)
        self.act('claim','b')
        with self.assertRaises(ValueError): self.act('renew')
        self.act('block','b')
        self.act('unblock')
        self.act('claim')
        self.act('release')
        self.act('add',task='X1')
        self.act('claim',task='X1')

    def test_dependencies(self):
        with self.assertRaises(ValueError): self.act('claim',task='H1')
        ids=set()
        for t in board.START:
            self.assertTrue(set(t['after'])<=ids)
            self.assertNotIn(t['id'],ids)
            ids.add(t['id'])

    def test_exploratory_report_while_test_stays_sealed(self):
        report = next(t for t in board.START if t['id'] == 'C6')
        for prerequisite in ('C2', 'A3'):
            self.assertEqual(board.status(self.b, report, self.now), 'waiting')
            self.b['work'][prerequisite] = {'status': 'done'}
        self.assertEqual(board.status(self.b, report, self.now), 'open')
        self.act('claim', task='C6')
        self.assertEqual(self.b['work']['C6']['status'], 'active')
        self.assertNotIn('C5', self.b['work'])

    def test_confirmatory_claim_requires_human_decision(self):
        for task in ('H1', 'H2', 'C3'):
            self.b['work'][task] = {'status': 'done'}
        with self.assertRaisesRegex(ValueError, 'human freeze decision'):
            self.act('claim', task='C5')
        self.act('claim', task='C5', approval='synthetic-decision')
        self.assertEqual(self.b['work']['C5']['approval'], 'synthetic-decision')

    def test_assignment_survives_lease(self):
        self.b['assignments']={'C1':{'agent':'worker','order':1}}
        with self.assertRaisesRegex(ValueError, 'assigned'):
            self.act('claim','other')
        self.act('claim','worker')
        self.act('release','worker')
        self.act('claim','worker')
        self.now+=dt.timedelta(hours=25)
        with self.assertRaisesRegex(ValueError, 'assigned'):
            self.act('claim','other')
        self.act('claim','worker')
        self.act('submit','worker')
        self.act('accept','reviewer')
