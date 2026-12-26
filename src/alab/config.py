"""Settings from the process environment, falling back to the checkout's local .env file.

The .env file is read on demand, never copied into os.environ (so child processes such as ssh do
not inherit its values), and its contents never appear in error messages.
"""

import os
import re
from pathlib import Path

from alab.paths import PROJECT_ROOT

ENV_FILE_NAME = ".env"
ENV_EXAMPLE_NAME = ".env.example"
# "NAME=" or "# NAME=" in .env.example, the list of every setting alab reads.
SETTING_LINE = re.compile(r"^#?\s*([A-Z][A-Z0-9_]*)=")
DEFAULT_STORAGE_DIR = ".alab"
# Before 2026-12-26 the default storage folder was called .kitchen.
OLD_STORAGE_DIR = ".kitchen"
UPLOADS_DIR = "uploads"
QUOTED_VALUE = re.compile(r"([\"'])(.*?)\1\s*(?:#.*)?")
INLINE_COMMENT = " #"


def setting(name: str) -> str | None:
    """Return a non-empty setting from the environment, else from .env, else None."""
    return os.environ.get(name) or _env_file_setting(name)


def setting_sources() -> dict[str, str | None]:
    """Where each setting named in .env.example is set ("environment", ".env" or None)."""
    example = PROJECT_ROOT / ENV_EXAMPLE_NAME
    lines = example.read_text(encoding="utf-8").splitlines() if example.is_file() else []
    names = [match[1] for line in lines if (match := SETTING_LINE.match(line))]
    return {name: _setting_source(name) for name in dict.fromkeys(names)}


def _setting_source(name: str) -> str | None:
    if os.environ.get(name):
        return "environment"
    return ENV_FILE_NAME if _env_file_setting(name) else None


def storage_root() -> Path:
    configured = setting("MATERIALS_STORAGE_ROOT")
    if configured:
        return Path(configured)
    default, old = PROJECT_ROOT / DEFAULT_STORAGE_DIR, PROJECT_ROOT / OLD_STORAGE_DIR
    if old.is_dir() and not default.exists():
        raise ValueError(
            f"the storage folder is now {DEFAULT_STORAGE_DIR}; move the old one first: "
            f"mv {OLD_STORAGE_DIR} {DEFAULT_STORAGE_DIR} (in {PROJECT_ROOT})"
        )
    return default


def default_upload_dir() -> Path:
    return storage_root() / UPLOADS_DIR


def _env_file_setting(name: str) -> str | None:
    path = PROJECT_ROOT / ENV_FILE_NAME
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, separator, raw = line.strip().partition("=")
        if separator and key.strip() == name:
            return _parse_value(name, raw.strip())
    return None


def _parse_value(name: str, raw: str) -> str | None:
    """Parse KEY=value with optional quotes and trailing comments; no interpolation."""
    if not raw or raw.startswith("#"):
        return None
    if raw[0] in "\"'":
        match = QUOTED_VALUE.fullmatch(raw)
        if not match:
            raise ValueError(f"Invalid quoted {name} in local .env")
        return match.group(2) or None
    return raw.split(INLINE_COMMENT, 1)[0].rstrip() or None
