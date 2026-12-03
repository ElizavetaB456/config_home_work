"""Command-line interface for the configuration translator."""

import argparse
import sys
from pathlib import Path

from src.parser import ConfigError, parse
from src.serializer import to_toml


def convert(input_path, output_path):
    """Read, translate and write UTF-8 configuration files."""
    source = Path(input_path).read_text(encoding="utf-8")
    result = to_toml(parse(source))
    Path(output_path).write_text(result, encoding="utf-8")


def main(argv=None):
    """Parse command-line options and report errors to stderr."""
    parser = argparse.ArgumentParser(description="Convert config to TOML")
    parser.add_argument("-i", "--input", required=True, help="Input file")
    parser.add_argument("-o", "--output", required=True, help="TOML file")
    args = parser.parse_args(argv)
    try:
        convert(args.input, args.output)
    except (OSError, UnicodeError, ConfigError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
