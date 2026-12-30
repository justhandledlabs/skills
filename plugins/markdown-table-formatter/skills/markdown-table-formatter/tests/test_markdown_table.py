"""Offline smoke checks. Run from any working directory; no fixtures required."""
from pathlib import Path
import runpy
import unittest
F=runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/format_markdown_table.py'))
class Smoke(unittest.TestCase):
    def test_list_fence_does_not_invert_later_code(self):
        table='|a|b|\n|---|---|\n|x|y|\n'
        for prefix in ['- step\n\n   ```\n  ```\n', '1. step\n\n ~~~\n~~~\n', '- ```\n  ```\n', '2) step\n   ~~~\n\nplain paragraph\n']:
            source=prefix+'\n'+table+'\n```\n'+table+'```\n'
            self.assertEqual(F['format_markdown'](source),source)

    def test_host_regressions(self):
        table='|a|b|\n|---|---|\n|x|y|\n'
        self.assertIsNone(F['split_row']('| x | y \\|'))
        self.assertFalse(F['is_separator'](['- - -','---']))
        for source in ['- <div>\n  '+table.replace('\n','\n  '), '1. item\n\n    ```md\n   '+table.replace('\n','\n   ')]:
            self.assertEqual(F['format_markdown'](source),source)
        self.assertNotIn('\ufeff',F['csv_to_table']('\ufeffA,B\nx,y\n'))
    def test_outdented_list_fence(self):
        for indent in ['', ' ']:
            source='- item\n  ```\n  code\n'+indent+'```\n\n|a|b|\n|---|---|\n|x|y|\n'
            self.assertEqual(F['format_markdown'](source),source)

    def test_escaped_pipe(self):
        self.assertEqual(F['split_row'](r'| x\|y | z |'),[r'x\|y','z'])
    def test_empty_edge_cells(self):
        self.assertEqual(F['split_row']('|| x ||'),['','x',''])
    def test_code_fence(self):
        text='```md\n|a|b|\n|---|---|\n|x|y|\n```\n'
        self.assertEqual(F['format_markdown'](text),text)
    def test_csv_pipe(self):
        out=F['csv_to_table']('A,B\n"x|y",z\n')
        self.assertEqual(F['split_row'](out.splitlines()[-1]),[r'x\|y','z'])
    def test_literal_csv(self):
        self.assertEqual(F['csv_cell']('<b>\n*'), '&#60;b&#62;<br>&#42;')
    def test_center_alignment(self):
        out=F['format_markdown']('| A |\n| :---: |\n| x |\n')
        self.assertTrue(F['is_separator'](F['split_row'](out.splitlines()[1])))
        self.assertEqual(F['format_markdown'](out),out)
if __name__=='__main__':unittest.main()
