import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('scanner', Path(__file__).parents[1] / 'scripts/scan_todo_fixme.py')
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)

class CommentTests(unittest.TestCase):
    def scan_text(self, text, suffix='.py'):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ('sample' + suffix)
            path.write_text(text, encoding='utf-8')
            before = path.read_bytes()
            result = scanner.scan([str(path)])
            self.assertEqual(path.read_bytes(), before)
            return result

    def test_python_string_is_not_comment(self):
        result = self.scan_text('message = "TODO: string"\n# FIXME: actual\n')
        self.assertEqual([item['tag'] for item in result['findings']], ['FIXME'])

    def test_multiple_markers_per_comment(self):
        result = self.scan_text('# TODO: first; FIXME: second; TODO: third\n')
        self.assertEqual([item['tag'] for item in result['findings']], ['TODO', 'FIXME', 'TODO'])
        self.assertEqual(result['counts']['TODO'], 2)
        self.assertEqual(result['counts']['FIXME'], 1)
        self.assertEqual([item['excerpt'] for item in result['findings']], ['first;', 'second;', 'third'])

    def test_python_multiline_string_and_inline_comment(self):
        result = self.scan_text('text = """\n# TODO: not a comment\n"""\nx = 1 # BUG: real\n')
        self.assertEqual([(item['tag'], item['line']) for item in result['findings']], [('BUG', 4)])

    def test_case_and_boundaries(self):
        result = self.scan_text('# TODOISH FIXMEs DEBUG\n# optimize: speed; hack: temporary; xxx: review\n')
        self.assertEqual([item['tag'] for item in result['findings']], ['OPTIMIZE', 'HACK', 'XXX'])

    def test_unfinished_python_reports_coverage_error(self):
        result = self.scan_text('# TODO: seen\ntext = """unfinished\n# FIXME: not known\n')
        self.assertEqual([item['tag'] for item in result['findings']], ['TODO'])
        self.assertEqual(len(result['parse_errors']), 1)

    def test_invalid_encoding_and_unsupported_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'bad.py').write_bytes(b'# TODO\xff')
            (root / 'other.txt').write_text('TODO', encoding='utf-8')
            result = scanner.scan([str(root / 'bad.py'), str(root / 'other.txt'), str(root / 'missing.py')])
            self.assertEqual(result['files_scanned'], 0)
            for key in ['unreadable_paths', 'skipped_paths', 'missing_paths']:
                self.assertEqual(len(result[key]), 1)
            self.assertFalse(result['coverage_complete'])

    def test_overlapping_paths_not_double_counted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'a.py'
            path.write_text('# TODO: one\n', encoding='utf-8')
            result = scanner.scan([folder, str(path)])
            self.assertEqual(result['files_scanned'], 1)
            self.assertEqual(result['counts']['TODO'], 1)

    def test_pruning_and_explicit_build_root(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / 'build' / 'project'
            root.mkdir(parents=True)
            (root / 'a.py').write_text('# TODO: one', encoding='utf-8')
            (root / 'vendor').mkdir()
            (root / 'vendor/b.py').write_text('# FIXME: excluded', encoding='utf-8')
            result = scanner.scan([str(root)])
            self.assertEqual(result['files_scanned'], 1)
            self.assertEqual(result['counts']['FIXME'], 0)

    def test_permission_failure_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'a.py'
            path.write_text('# TODO', encoding='utf-8')
            with patch.object(Path, 'read_text', side_effect=PermissionError):
                result = scanner.scan([str(path)])
            self.assertEqual(result['unreadable_paths'], [str(path)])
            self.assertFalse(result['coverage_complete'])

    def test_parsed_javascript_empty_findings_complete(self):
        result = self.scan_text('const a = 1;', '.js')
        self.assertEqual(result['findings'], [])
        self.assertTrue(result['coverage_complete'])

    def test_missing_javascript_parser_still_incomplete(self):
        with patch('subprocess.run', side_effect=FileNotFoundError('node unavailable')):
            result = self.scan_text('const a = 1;', '.js')
        self.assertEqual(result['findings'], [])
        self.assertFalse(result['coverage_complete'])
        self.assertTrue(result['parse_errors'])

    def test_bom_python_and_column(self):
        result = self.scan_text('\ufeffx = 1 # TODO: actual')
        self.assertEqual(result['findings'][0]['column'], 9)
        self.assertTrue(result['coverage_complete'])

    def test_cli_incomplete_exit_and_report(self):
        import json
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as folder:
            run = subprocess.run([sys.executable, '-B', str(Path(scanner.__file__).resolve()), folder, '--format', 'json'], capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertFalse(json.loads(run.stdout)['coverage_complete'])

    def test_unclosed_python_quote_not_promoted_to_comment(self):
        result = self.scan_text('# TODO: valid\nx = "unfinished # FIXME: not established\n')
        self.assertEqual([item['tag'] for item in result['findings']], ['TODO'])
        self.assertFalse(result['coverage_complete'])

    def test_markdown_escapes_source_markup(self):
        import contextlib
        import io
        result = self.scan_text('# TODO: <script>bad</script> [click](https://example.test)\n')
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            scanner.print_markdown(result)
        report = stream.getvalue()
        self.assertNotIn('<script>', report)
        self.assertNotIn('[click](', report)
        self.assertIn('&lt;script&gt;', report)

    def test_output_failure_is_not_success(self):
        import contextlib
        import io
        class BrokenOutput:
            def write(self, value): raise OSError('synthetic failure')
            def flush(self): raise OSError('synthetic failure')
        with contextlib.redirect_stderr(io.StringIO()), patch.object(scanner.sys, 'stdout', BrokenOutput()):
            self.assertFalse(scanner.emit_report(scanner.scan([]), 'json'))

    def test_absent_output_is_not_success(self):
        with patch.object(scanner.sys, 'stdout', None):
            self.assertFalse(scanner.emit_report(scanner.scan([]), 'json'))

if __name__ == '__main__':
    unittest.main()
