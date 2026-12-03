"""Integration tests for TOML output and command-line options."""

import io
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from src.main import main
from src.parser import parse
from src.serializer import to_toml


class IntegrationTests(unittest.TestCase):
    """Validate generated TOML using the standard library reader."""

    def test_examples(self):
        """Translate all three examples and compare their values."""
        for path in Path('examples').glob('*.cfg'):
            with self.subTest(path=path):
                value = parse(path.read_text(encoding='utf-8'))
                self.assertEqual(tomllib.loads(to_toml(value)), value)

    def test_root_values(self):
        """Wrap non-table roots in a named TOML entry."""
        for source in ['.5', 'q(текст)', '[.5 q(x)]']:
            value = parse(source)
            self.assertEqual(tomllib.loads(to_toml(value)), {'VALUE': value})

    def test_escaping(self):
        """Preserve special characters in TOML strings."""
        value = {'A': '"\\\n\t\x00\x7fПривет'}
        self.assertEqual(tomllib.loads(to_toml(value)), value)

    def test_cli(self):
        """Write output through the specified command-line paths."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'input.cfg'
            target = Path(folder) / 'output.toml'
            source.write_text('{A = .5}', encoding='utf-8')
            self.assertEqual(main(['-i', str(source), '-o', str(target)]), 0)
            self.assertEqual(tomllib.loads(target.read_text()), {'A': .5})

    def test_cli_error(self):
        """Report invalid syntax without creating an output file."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'input.cfg'
            target = Path(folder) / 'output.toml'
            source.write_text('{A = 1}', encoding='utf-8')
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                status = main(['-i', str(source), '-o', str(target)])
            self.assertEqual(status, 1)
            self.assertIn('Syntax error', stderr.getvalue())
            self.assertFalse(target.exists())
