"""比较两个真实程序的可观察行为。请从仓库根目录执行 make compare。"""
import ast
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CPP = ROOT / 'timeline'
RUST = ROOT / 'rust-timeline'
META = json.loads((RUST/'stage.json').read_text(encoding='utf-8'))
N = META['cpp_number']


def records(project, exe, *args):
    program = project / '.build' / 'native' / f'stage-{N}' / exe
    lines = subprocess.check_output([program, *args], text=True).splitlines()
    rows = []
    for row in lines:
        module, function, source, line, level, text = row.split('|', 5)
        if not source or int(line) <= 0:
            raise ValueError(f'来源无效 {row}')
        rows.append((module, function, int(level), text))
    return rows


class CompareLogs(unittest.TestCase):
    def test_stage(self):
        for project in (CPP, RUST):
            # 只解析常量，不执行打包脚本。
            tree = ast.parse((project/'pack.py').read_text(encoding='utf-8'))
            fields = {node.targets[0].id: ast.literal_eval(node.value)
                      for node in tree.body if isinstance(node, ast.Assign)
                      and isinstance(node.targets[0], ast.Name)
                      and node.targets[0].id in ('STAGE', 'BASE')}
            self.assertEqual(fields.get('STAGE'), f'stage-{N}')
            expected = META['cpp_commit'] if project == CPP else META.get('rust_commit')
            if expected:
                self.assertEqual(fields.get('BASE'), expected)
            self.assertIn(f'/stage-{N}\n', (project/'build_env.mk').read_text(encoding='utf-8'))

    def test_call_sites(self):
        expected = [('demo', fn, 3, 'value=7') for fn in ('origin', 'relay')]
        for project in (CPP, RUST):
            with self.subTest(project=project.name):
                self.assertEqual(records(project, 'compare'), expected)

    def test_levels(self):
        levels = [('demo', 'main', i, name) for i, name in enumerate(('info','debug','trace'), 3)]
        for project in (CPP, RUST):
            for exe in ('compare', 'info'):
                with self.subTest(project=project.name, exe=exe):
                    expected = levels[:1] if exe == 'info' else levels
                    self.assertEqual(records(project, exe, 'levels'), expected)


    def test_marks(self):
        expected = [('demo', 'main', 5, '==> Run Here <=='),
                    ('demo', 'main', 2, '!!! Undo !!!')]
        self.assertEqual(records(CPP, 'marks'), expected)
        self.assertEqual(records(RUST, 'compare', 'marks'), expected)


if __name__ == '__main__':
    unittest.main(verbosity=2)
