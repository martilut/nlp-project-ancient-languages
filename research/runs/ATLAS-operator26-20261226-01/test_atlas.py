import unittest
from build import dateinfo,key,token_classes
import re
class Scope(unittest.TestCase):
    def test_dates(self):
        for label in ('ca. 1448','1498-1535','nach 1497','1495-1505',''):
            self.assertEqual(dateinfo(label)[1],'Unplaced')
        self.assertEqual(dateinfo('1487/88'),('range','1451–1500'))
        self.assertEqual(dateinfo('1570'),('year','1551–1600'))
        self.assertEqual(dateinfo('1500')[1],'1451–1500')
        self.assertEqual(dateinfo('1501')[1],'1501–1550')
    def test_forms(self):
        self.assertEqual(key('O\u200drt'),'ort')
        self.assertEqual(key('ſTERCK'),'sterck')
        self.assertNotEqual(key('ß'),key('ss'))
        self.assertEqual(key('i\u0301'),key('í'))
        sample=' Áß = 12. B\u200do '
        self.assertEqual(re.findall(token_classes([{'text':sample}]),sample),['Áß','12','B\u200do'])
