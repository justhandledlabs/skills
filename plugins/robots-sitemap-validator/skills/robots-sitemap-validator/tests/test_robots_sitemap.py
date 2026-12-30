import importlib.util
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('scanner', Path(__file__).parents[1] / 'scripts/scan_robots_sitemap.py')
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)

class SitemapInputTests(unittest.TestCase):
    def test_referenced_sitemap_coverage_is_explicit(self):
        for name in ('sitemap.xml.gz', 'other.xml', 'sitemap.xml'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                robots = root / 'robots.txt'
                robots.write_text(f'User-agent: *\nSitemap: https://example.test/{name}', encoding='utf-8')
                sitemap = root / name
                sitemap.write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.test/</loc></url></urlset>', encoding='utf-8')
                before = {p.name: p.read_bytes() for p in root.iterdir()}
                result = scanner.scan([str(robots)])
                self.assertEqual(result['unexamined_sitemaps'], [str(sitemap)])
                self.assertIn('RSV012', {f['code'] for f in result['findings']})
                result = scanner.scan([str(root)])
                self.assertEqual(bool(result['unexamined_sitemaps']), name != 'sitemap.xml')
                self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})
                cli = subprocess.run([sys.executable, '-B', str(Path(__file__).parents[1] / 'scripts/scan_robots_sitemap.py'), '--format', 'json', str(root)], capture_output=True, text=True, timeout=10)
                self.assertEqual(cli.returncode, 0 if name == 'sitemap.xml' else 2, cli.stderr)

    def test_xml_file_and_stdin_agree(self):
        for xml in ['<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.test/</loc></url></urlset>',
                    '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>https://example.test/sitemap.xml</loc></sitemap></sitemapindex>',
                    '\ufeff<?xml version="1.0"?><s:urlset xmlns:s="http://www.sitemaps.org/schemas/sitemap/0.9"><s:url><s:loc>https://example.test/</s:loc></s:url></s:urlset>']:
            with self.subTest(xml=xml), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / 'sitemap.xml'
                path.write_text(xml, encoding='utf-8')
                self.assertEqual(scanner.scan([str(path)])['findings'], [])
                self.assertEqual(scanner.scan([], xml)['findings'], [])

    def test_wrong_root_reported(self):
        result = scanner.scan([], '<other/>')
        self.assertEqual([f['code'] for f in result['findings']], ['RSV009'])

    def test_malformed_xml_reported(self):
        result = scanner.scan([], '<urlset>')
        self.assertEqual([f['code'] for f in result['findings']], ['RSV005'])

    def test_robots_stdin_still_checked(self):
        codes = {f['code'] for f in scanner.scan([], 'User-agent: *\nDisallow: /\n')['findings']}
        self.assertEqual(codes, {'RSV001', 'RSV003'})

    def test_non_loc_suffix_is_not_url(self):
        result = scanner.scan([], '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><notloc>not a URL</notloc><loc>https://example.test/</loc></url></urlset>')
        self.assertEqual(result['findings'], [])

    def test_invalid_bracket_url_returns_finding_not_crash(self):
        for text in ['<urlset><url><loc>https://[broken/</loc></url></urlset>',
                     'User-agent: *\nSitemap: https://[broken/']:
            with self.subTest(text=text):
                self.assertIn('RSV006', {f['code'] for f in scanner.scan([], text)['findings']})

    def test_bom_and_inline_comments(self):
        findings = scanner.scan([], '\ufeffUser-agent: ExampleBot\nDisallow: / # review\nSitemap: https://example.test/sitemap.xml')['findings']
        self.assertEqual([f['code'] for f in findings], ['RSV001'])
        self.assertNotIn('blocks the whole site', findings[0]['message'])

    def test_mixed_schemes_and_relative_url(self):
        result = scanner.scan([], '<urlset><url><loc>/relative</loc></url><url><loc>http://example.test/</loc></url><url><loc>https://example.test/</loc></url></urlset>')
        self.assertEqual({f['code'] for f in result['findings']}, {'RSV006', 'RSV008', 'RSV011'})

    def test_missing_and_ignored_paths_reported_without_mutation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            robots = root / 'robots.txt'
            robots.write_text('User-agent: *\nSitemap: https://example.test/sitemap.xml', encoding='utf-8')
            ignored = root / 'node_modules'
            ignored.mkdir()
            (ignored / 'robots.txt').write_text('Disallow: /', encoding='utf-8')
            original = robots.read_bytes()
            result = scanner.scan([folder, str(root / 'missing')])
            self.assertEqual(result['files_scanned'], 1)
            self.assertEqual(result['missing_paths'], [str(root / 'missing')])
            self.assertEqual([f['code'] for f in result['findings']], ['RSV004', 'RSV012'])
            self.assertEqual(robots.read_bytes(), original)

    def test_invalid_encoding_is_not_clean_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'robots.txt'
            path.write_bytes(b'User-agent: *\n\xff')
            result = scanner.scan([str(path)])
            self.assertEqual(result['files_scanned'], 0)
            self.assertEqual(result['unreadable_paths'], [str(path)])

    def test_permission_denied_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'robots.txt'
            path.write_text('User-agent: *', encoding='utf-8')
            with patch.object(Path, 'read_text', side_effect=PermissionError):
                result = scanner.scan([str(path)])
            self.assertEqual(result['unreadable_paths'], [str(path)])
            self.assertEqual(result['files_scanned'], 0)

    def test_unsupported_explicit_file_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'notes.txt'
            path.write_text('not a supported file', encoding='utf-8')
            result = scanner.scan([str(path)])
            self.assertEqual(result['skipped_paths'], [str(path)])

    def test_no_input_report_does_not_claim_clean(self):
        import contextlib
        import io
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            scanner.print_markdown(scanner.scan([]))
        self.assertIn('not a clean audit', stream.getvalue())

    def test_explicit_root_inside_build_is_scanned(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / 'build' / 'site'
            root.mkdir(parents=True)
            (root / 'robots.txt').write_text('User-agent: *', encoding='utf-8')
            self.assertEqual(scanner.scan([str(root)])['files_scanned'], 1)

    def test_directory_error_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            denied = str(Path(folder) / 'denied')
            def failed_walk(path, onerror):
                onerror(PermissionError(13, 'synthetic denied directory', denied))
                return iter([])
            with patch.object(scanner.os, 'walk', side_effect=failed_walk):
                result = scanner.scan([folder])
            self.assertEqual(result['unreadable_paths'], [denied])

    def test_cli_reports_missing_and_empty_inputs(self):
        import json
        import subprocess
        import sys
        helper = str(Path(scanner.__file__).resolve())
        for args in [[], ['nonexistent-synthetic-path-7824']]:
            run = subprocess.run([sys.executable, helper, '--format', 'json', *args], capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(json.loads(run.stdout)['files_scanned'], 0)
            self.assertNotIn('Traceback', run.stderr)

    def test_cli_xml_stdin(self):
        import json
        import subprocess
        import sys
        run = subprocess.run([sys.executable, str(Path(scanner.__file__).resolve()), '--stdin', '--format', 'json'], input='<urlset><url><loc>https://example.test/</loc></url></urlset>', capture_output=True, text=True)
        self.assertEqual(run.returncode, 0)
        self.assertEqual([f['code'] for f in json.loads(run.stdout)['findings']], ['RSV011'])

    def test_extension_loc_not_mistaken_for_page_url(self):
        xml = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"><url><loc>https://example.test/page</loc><image:image><image:loc>relative-extension-value</image:loc></image:image></url></urlset>'
        self.assertEqual(scanner.scan([], xml)['findings'], [])

    def test_missing_empty_duplicate_or_nested_loc(self):
        for entry in ['<url/>', '<url><loc/></url>', '<url><loc> </loc></url>', '<url><wrapper><loc>https://example.test/</loc></wrapper></url>', '<url><loc>https://example.test/</loc><loc>https://example.test/2</loc></url>', '<url><loc><nested>https://example.test/</nested></loc></url>']:
            with self.subTest(entry=entry):
                xml = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + entry + '</urlset>'
                self.assertEqual({f['code'] for f in scanner.scan([], xml)['findings']}, {'RSV010'})

    def test_namespace_error_is_not_clean(self):
        for ns in ['', ' xmlns="urn:not-sitemaps"']:
            self.assertIn('RSV011', {f['code'] for f in scanner.scan([], '<urlset' + ns + '><url><loc>https://example.test/</loc></url></urlset>')['findings']})

    def test_index_requires_direct_loc_too(self):
        xml = '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap/></sitemapindex>'
        self.assertEqual([f['code'] for f in scanner.scan([], xml)['findings']], ['RSV010'])

    def test_report_does_not_render_source_html(self):
        import contextlib
        import io
        result = scanner.scan([], '<other/>')
        result['findings'][0]['file'] = '<img src=x onerror=alert(1)>.xml'
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            scanner.print_markdown(result)
        self.assertNotIn('<img', stream.getvalue())

    def test_output_absent_or_broken_is_failure(self):
        import contextlib
        import io
        class Broken:
            def write(self, text): raise OSError('synthetic output failure')
            def flush(self): raise OSError('synthetic output failure')
        for target in [None, Broken()]:
            with patch.object(scanner.sys, 'stdout', target), contextlib.redirect_stderr(io.StringIO()):
                self.assertFalse(scanner.emit_report(scanner.scan([]), 'json'))

    def test_identical_input_paths_not_double_counted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'robots.txt'
            path.write_text('User-agent: *\nDisallow: /', encoding='utf-8')
            result = scanner.scan([folder, str(path)])
            self.assertEqual(result['files_scanned'], 1)
            self.assertEqual(len(result['findings']), 2)

if __name__ == '__main__':
    unittest.main()
