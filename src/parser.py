"""Parse configuration files and evaluate constants using Lark."""

import math
from pathlib import Path

from lark import Lark, Transformer, v_args
from lark.exceptions import UnexpectedInput, VisitError


class ConfigError(ValueError):
    """Report invalid configuration syntax or semantics."""


GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark.open(str(GRAMMAR), parser="lalr", maybe_placeholders=False)


@v_args(inline=True)
class Evaluator(Transformer):
    """Convert parse tree nodes into Python values."""

    def __init__(self):
        """Create an independent constant environment."""
        super().__init__()
        self.constants = {}

    def number(self, token):
        """Convert a decimal token to a finite float."""
        value = float(token)
        if not math.isfinite(value):
            raise ConfigError("Number is outside the supported range")
        return value

    def string(self, token):
        """Remove the q( and ) delimiters."""
        return str(token)[len("q("):-len(")")]

    def array(self, *values):
        """Collect array elements in order."""
        return list(values)

    def pair(self, name, value):
        """Return a dictionary entry."""
        return str(name), value

    def dictionary(self, *pairs):
        """Build a dictionary and reject duplicate keys."""
        result = {}
        for name, value in pairs:
            if name in result:
                raise ConfigError(f"Duplicate key: {name}")
            result[name] = value
        return result

    def definition(self, name, value):
        """Register a constant before subsequent references."""
        if name in self.constants:
            raise ConfigError(f"Duplicate constant: {name}")
        self.constants[name] = value

    def reference(self, name):
        """Resolve an already declared constant."""
        if name not in self.constants:
            raise ConfigError(f"Undefined constant: {name}")
        return self.constants[name]

    def start(self, *items):
        """Return the final configuration without declarations."""
        return items[-1]


def parse(text):
    """Parse source text or raise a readable configuration error."""
    try:
        return Evaluator().transform(PARSER.parse(text))
    except UnexpectedInput as error:
        context = error.get_context(text)
        message = f"Syntax error: line {error.line}, column {error.column}"
        raise ConfigError(f"{message}\n{context}") from error
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from error
        raise
