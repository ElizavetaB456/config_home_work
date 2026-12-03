"""Tests for syntax, nesting and constant evaluation."""

import unittest

from src.parser import ConfigError, parse


class ParserTests(unittest.TestCase):
    """Check every language construct and invalid inputs."""

    def test_numbers(self):
        """Accept both decimal forms."""
        self.assertEqual(parse('[12.5 .25 0.0]'), [12.5, .25, 0.0])

    def test_strings(self):
        """Preserve spaces, semicolons and empty strings."""
        self.assertEqual(parse('[q(Привет; мир) q()]'), ['Привет; мир', ''])

    def test_comments(self):
        """Ignore comments outside strings."""
        self.assertEqual(parse('; comment\n{A = .5 ; end\n}'), {'A': .5})

    def test_nested(self):
        """Allow nested arrays and dictionaries in both directions."""
        source = '{A = [{B = [1.0]} []], C = {D = {}}}'
        expected = {'A': [{'B': [1.0]}, []], 'C': {'D': {}}}
        self.assertEqual(parse(source), expected)

    def test_constants(self):
        """Resolve all value types and chained declarations."""
        source = '(def A .5)(def B q(x))(def C [$A$ $B$])'
        source += '(def D {X = $C$}) {Y = $D$, Z = $A$}'
        self.assertEqual(parse(source), {'Y': {'X': [.5, 'x']}, 'Z': .5})

    def test_invalid_syntax(self):
        """Reject invalid tokens and missing delimiters."""
        cases = ['1', '-1.0', '1.', '1e2', '{a = .5}', '{A1 = .5}',
                 '[1.0, 2.0]', '{A = .5 B = .6}', 'q(open', '[.5',
                 '{A = .5', '$A', '(def A .5', '', '{} {}']
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(ConfigError):
                    parse(source)

    def test_semantic_errors(self):
        """Reject undefined constants and duplicate names."""
        cases = ['$A$', '(def A $B$)(def B .5) $A$',
                 '(def A .5)(def A .6) $A$', '{A = .5, A = .6}']
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(ConfigError):
                    parse(source)

    def test_independent_calls(self):
        """Do not leak constants between documents."""
        parse('(def A .5) $A$')
        with self.assertRaises(ConfigError):
            parse('$A$')
