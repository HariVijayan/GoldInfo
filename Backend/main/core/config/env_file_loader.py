"""
Reads the Backend/.env file, so tuning the server never needs code changes.

Format: one KEY=value per line. Blank lines and lines starting with # are
ignored. Values may be wrapped in single or double quotes, and an unquoted
value may end with a comment ( # like this).

Precedence, highest first:
1. real environment variables (set in the shell or by the host),
2. the .env file,
3. the defaults in settings.py.

A missing or unreadable .env file is not an error: the defaults apply.
"""

from __future__ import annotations

import logging
import os
import re
from pathlib import Path
from typing import MutableMapping

logger = logging.getLogger("goldinfo.settings")

_KEY_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_INLINE_COMMENT_PATTERN = re.compile(r"\s+#.*$")


def _parse_value(raw_value: str) -> str:
    stripped_value = raw_value.strip()
    if len(stripped_value) >= 2 and stripped_value[0] == stripped_value[-1] and stripped_value[0] in "\"'":
        return stripped_value[1:-1]
    return _INLINE_COMMENT_PATTERN.sub("", stripped_value).strip()


def parse_env_file_text(file_text: str) -> dict[str, str]:
    """The KEY=value pairs of an env file's text. Malformed lines are skipped."""

    parsed_values: dict[str, str] = {}
    for line_number, raw_line in enumerate(file_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line.removeprefix("export ").lstrip()

        key, separator, raw_value = line.partition("=")
        key = key.strip()
        if not separator or not _KEY_PATTERN.match(key):
            logger.warning("Ignoring line %d of the env file: not KEY=value", line_number)
            continue
        parsed_values[key] = _parse_value(raw_value)
    return parsed_values


def apply_env_file(
    env_file_path: Path,
    environment: MutableMapping[str, str] | None = None,
) -> list[str]:
    """
    Put the file's values into the environment, never replacing a variable
    that is already set. Returns the names that were applied.
    """

    target_environment = os.environ if environment is None else environment

    try:
        file_text = env_file_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    except (OSError, UnicodeDecodeError) as exc:
        logger.warning("Could not read the env file %s: %s", env_file_path, exc)
        return []

    applied_names: list[str] = []
    for name, value in parse_env_file_text(file_text).items():
        if name not in target_environment:
            target_environment[name] = value
            applied_names.append(name)
    return applied_names
