"""Synthetic source is parsed, never executed. Requires pinned dependencies."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('todo',Path(__file__).resolve().parents[1]/'scripts/scan_todo_fixme.py')
scanner=importlib.util.module_from_spec(spec);spec.loader.exec_module(scanner)
FIXTURES={
 '.py':'x="TODO fake"\n# FIXME real',
 '.js':'const x="TODO fake"; // FIXME real',
 '.ts':'const x:string="TODO fake"; // FIXME real',
 '.jsx':'const x=<p>TODO fake{/* FIXME real */}</p>;',
 '.tsx':'const x=<p>TODO fake{/* FIXME real */}</p>;',
 '.go':'package main\nvar x="TODO fake" // FIXME real',
 '.java':'class F {String x="TODO fake"; /* FIXME real */}',
 '.rb':'x="TODO fake" # FIXME real',
 '.php':'<?php $x="TODO fake"; // FIXME real',
 '.c':'char *x="TODO fake"; /* FIXME real */',
 '.cpp':'auto x=R"(TODO fake)"; // FIXME real',
 '.cs':'var x=@"TODO fake"; // FIXME real',
 '.rs':'fn main(){let x="TODO fake";} // FIXME real',
 '.md':'`TODO fake`\n<!-- FIXME real -->',
}
class ParserIntegration(unittest.TestCase):
    def scan(self,extension,source):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/('fixture'+extension)
            path.write_text(source,encoding='utf-8',newline='')
            return scanner.scan([str(path)])
    def test_languages(self):
        self.assertEqual(set(FIXTURES),scanner.EXTENSIONS)
        for extension,source in FIXTURES.items():
            with self.subTest(extension=extension):
                result=self.scan(extension,source)
                self.assertTrue(result['coverage_complete'],result)
                self.assertEqual([f['tag'] for f in result['findings']],['FIXME'])
    def test_unicode_locations(self):
        for separator in ['\n','\r\n','\u2028','\u2029']:
            result=self.scan('.js','const a="🦊";'+separator+'// 🦊 TODO: real')
            self.assertTrue(result['coverage_complete'])
            self.assertEqual((result['findings'][0]['line'],result['findings'][0]['column']),(2,6))
    def test_markdown_examples(self):
        result=self.scan('.md','```html\n<!-- TODO: fake -->\n```\n\nText `<!-- TODO: fake -->` <!-- FIXME: real -->')
        self.assertTrue(result['coverage_complete'])
        self.assertEqual([f['tag'] for f in result['findings']],['FIXME'])
    def test_syntax_failure(self):
        for extension,source in [('.js','// TODO\nconst a = ;'),('.c','// TODO\nint main( {')]:
            result=self.scan(extension,source)
            self.assertFalse(result['coverage_complete'])
            self.assertTrue(result['parse_errors'])
            self.assertEqual(result['findings'],[])
if __name__=='__main__':unittest.main()
