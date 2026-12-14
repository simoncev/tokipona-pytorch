"""Check project imports without loading Torch, Ollama or any book data."""
import ast
from collections import deque
from importlib.util import resolve_name
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = 'tokipona_torch'
SHARED = PACKAGE + '.shared'
TRAINING = PACKAGE + '.training'
RUNTIME = PACKAGE + '.runtime'
READING = 'applications.end_user'
RESEARCH = 'applications.research'
COMMON = 'applications.shared'
APP_BASE = {'applications', COMMON, RUNTIME, SHARED, PACKAGE}
PROJECT_ROOTS = {PACKAGE, 'applications', 'scripts', 'tests', 'tools', 'distribution'}
ALLOWED = {
    SHARED: {SHARED},
    'distribution': {'distribution', SHARED, PACKAGE},
    TRAINING: {TRAINING, SHARED},
    RUNTIME: {RUNTIME, SHARED},
    'applications': set(),
    COMMON: APP_BASE,
    READING: APP_BASE | {READING},
    RESEARCH: APP_BASE | {RESEARCH, TRAINING},
    'legacy': APP_BASE | {'legacy', READING, RESEARCH},
    PACKAGE: set(),  # __init__.py is metadata only
}


def layer(module):
    if module.startswith('applications.'):
        group = '.'.join(module.split('.')[:2])
        return group if group in (READING, RESEARCH, COMMON) else 'legacy'
    if module.startswith(PACKAGE + '.'):
        return '.'.join(module.split('.')[:2])
    return module.split('.')[0]


def imports(tree, package, modules):
    """Resolve imports in all scopes, including aliased re-exports and local imports."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, node.lineno
        elif isinstance(node, ast.ImportFrom):
            base = resolve_name('.' * node.level + (node.module or ''), package)
            for alias in node.names:
                child = f'{base}.{alias.name}'
                yield child if child in modules else base, node.lineno
        elif isinstance(node, ast.Call) and node.args:
            if ast.unparse(node.func) in ('__import__', 'import_module', 'importlib.import_module'):
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    yield resolve_name(arg.value, package), node.lineno


def violations(files):
    """Return shortest offending paths, with the import line for each hop."""
    sources = {}
    for filename, source in files.items():
        path = Path(filename).with_suffix('')
        is_init = path.name == '__init__'
        module = '.'.join((path.parent if is_init else path).parts)
        package = module if is_init else module.rpartition('.')[0]
        sources[module] = (ast.parse(source, filename), package)

    graph = {}
    for module, (tree, package) in sources.items():
        edges = {}
        for target, line in imports(tree, package, sources):
            if target.split('.')[0] not in PROJECT_ROOTS:
                continue
            edges.setdefault(target, line)
            # Importing a submodule also executes its package initializers.
            parent = target.rpartition('.')[0]
            while parent and parent != PACKAGE:
                if parent in sources:
                    edges.setdefault(parent, line)
                parent = parent.rpartition('.')[0]
        graph[module] = edges

    errors = []
    for origin in sorted(graph):
        allowed = ALLOWED.get(layer(origin))
        if allowed is None:  # Legacy shims are traversed, never trusted as an inner layer.
            continue
        seen = {origin}
        queue = deque([(origin, origin)])
        while queue:
            current, chain = queue.popleft()
            for target, line in graph.get(current, {}).items():
                if target in seen:
                    continue
                seen.add(target)
                route = f'{chain}:{line} -> {target}'
                if layer(target) not in allowed:
                    errors.append(route)
                queue.append((target, route))
    return errors


class ArchitectureTests(unittest.TestCase):
    def test_repository_imports(self):
        files = {str(path.relative_to(ROOT)): path.read_bytes()
                 for folder in (PACKAGE, 'applications', 'distribution')
                 for path in (ROOT / folder).rglob('*.py')}
        for folder in ('training', 'runtime', 'shared'):
            self.assertIn(str(Path(PACKAGE, folder, '__init__.py')), files)
        errors = violations(files)
        self.assertFalse(errors, 'Forbidden project imports\n' + '\n'.join(errors))

    def test_valid_imports_and_cycles(self):
        self.assertEqual(violations({
            'applications/main.py': 'from tokipona_torch import __version__\nimport tokipona_torch.runtime.api',
            'tokipona_torch/runtime/api.py': 'from ..shared import text',
            'tokipona_torch/training/data.py': 'from ..shared.text import words',
            'tokipona_torch/shared/text.py': 'from .helpers import normalize',
            'tokipona_torch/shared/helpers.py': 'import tokipona_torch.shared.text',
        }), [])

    def test_application_roles(self):
        for origin, target in (
            (READING, RESEARCH), (RESEARCH, READING), (COMMON, RESEARCH),
            (COMMON, READING), (READING, 'applications.research.evidence.index'), (READING, TRAINING),
            (READING, 'applications.server'), (COMMON, 'applications.book_cli.main'),
        ):
            with self.subTest(origin=origin, target=target):
                path = origin.replace('.', '/') + '/main.py'
                self.assertIn(f'{origin}.main:1 -> {target}',
                              violations({path: f'import {target}'}))
        self.assertEqual(violations({
            'applications/research/main.py': f'import {TRAINING}.data\nimport {RUNTIME}.search',
            'applications/end_user/main.py': f'import {COMMON}.web\nimport {RUNTIME}.collection',
        }), [])

    def test_deferred_import_through_legacy_reexport(self):
        errors = violations({
            'tokipona_torch/runtime/api.py': 'def run():\n    from .. import pilot as legacy',
            'tokipona_torch/pilot.py': 'from .training.pilot import run_pilot',
        })
        self.assertIn('tokipona_torch.runtime.api:2 -> tokipona_torch.pilot:1 -> '
                      'tokipona_torch.training.pilot', errors)

    def test_forbidden_directions(self):
        for target in (TRAINING, RUNTIME, RESEARCH, READING, 'scripts.build_collection'):
            with self.subTest(target=target):
                self.assertTrue(violations({'distribution/build.py': f'import {target}'}))
        for folder, target in (
            ('runtime', 'distribution.build'), ('training', 'distribution.install'),
            ('training', RUNTIME), ('runtime', TRAINING),
            ('shared', TRAINING), ('shared', RUNTIME),
            ('shared', 'applications.server'), ('runtime', 'scripts.prepare'),
            ('training', 'tests.helpers'), ('training', PACKAGE + '.__main__'),
        ):
            with self.subTest(folder=folder, target=target):
                errors = violations({f'{PACKAGE}/{folder}/bad.py': f'import {target} as bad'})
                self.assertEqual(errors, [f'{PACKAGE}.{folder}.bad:1 -> {target}'])

    def test_application_cannot_reach_training_via_initializer(self):
        errors = violations({
            'applications/main.py': 'import tokipona_torch.runtime.api',
            'tokipona_torch/runtime/__init__.py': 'importlib.import_module("tokipona_torch.training")',
        })
        self.assertIn('applications.main:1 -> tokipona_torch.runtime:1 -> tokipona_torch.training',
                      errors)
