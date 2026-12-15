"""Run offline against this release. Mutations affect only a temporary list."""
import unittest
from unittest.mock import patch
import engine as e

class Challenge(unittest.TestCase):
    def test_scope(self):
        with self.assertRaises(LookupError):
            e.query('CRCL','sales','26Q')
        for k,v in [('gross',864.888),('other',207.264),('reserve',657.624)]:
            self.assertEqual(e.query('CRCL',k,'26Q'),(v,'C4'))

    def test_packet(self):
        row=next(r for r in e.facts if r['ticker']=='CRCL' and r['metric']=='other' and r.get('start')=='2026-07-01')
        rest=[r for r in e.facts if r is not row]
        for replacement in [[],[row,row],[dict(row,unit='shares')],[dict(row,start='2026-01-01')]]:
            with self.subTest(change=replacement),patch.object(e,'facts',rest+replacement):
                with self.assertRaises(LookupError):
                    e.query('CRCL','reserve','26Q')

if __name__=='__main__':
    unittest.main()
