from pathlib import Path
import runpy
import unittest
ROOT=Path(__file__).resolve().parents[1]
F=runpy.run_path(str(ROOT/'scripts/generate_license.py'))
class Smoke(unittest.TestCase):
    def test_mit(self):
        expected=(ROOT/'references/licenses/mit.txt').read_text().replace('{holder}','Example Holder').replace('{year}','2026').rstrip()+'\n'
        self.assertEqual(F['render']('mit','Example Holder',2026),expected)
    def test_literal_holder(self):
        self.assertIn('Name {year}',F['render']('mit','Name {year}',2026))
    def test_unknown(self):
        with self.assertRaises(ValueError):F['render']('unknown','Name',2026)
    def test_invalid_holder(self):
        with self.assertRaises(ValueError):F['render']('mit',42,2026)
if __name__=='__main__':unittest.main()
