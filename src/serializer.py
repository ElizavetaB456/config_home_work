"""Serialize supported values as valid TOML 1.0."""

import json


def quote(value):
    """Escape a string using TOML-compatible basic string escapes."""
    return json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")


def format_value(value):
    """Render scalars, arrays and inline tables recursively."""
    if isinstance(value, str):
        return quote(value)
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(map(format_value, value)) + "]"
    if isinstance(value, dict):
        entries = (format_entry(key, item) for key, item in value.items())
        return "{" + ", ".join(entries) + "}"
    raise TypeError("Unsupported value")


def format_entry(key, value):
    """Render a TOML key-value pair."""
    return f"{key} = {format_value(value)}"


def to_toml(value):
    """Render a root table or wrap a non-table root in VALUE."""
    if not isinstance(value, dict):
        value = {"VALUE": value}
    return "".join(format_entry(k, v) + "\n" for k, v in value.items())
