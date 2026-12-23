from types import SimpleNamespace
import datetime as dt
import json
import unittest
import board


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.b=json.loads((board.DOCS/'initial.json').read_text())
        self.now=dt.datetime(2026,12,22,tzinfo=board.UTC)

    def act(self,action,owner='a',task='C1'):
        args=SimpleNamespace(action=action,task=task,note='test',agent=owner,
            approval='',link='https://github.com/'+board.REPO+'/pull/1',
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
