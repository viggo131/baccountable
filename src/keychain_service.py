"""
keychain_service.py — macOS Keychain storage for OpenAI API key.

If keychain commands fail, callers should fall back to local config storage.
"""

from __future__ import annotations

import subprocess


SERVICE_NAME = "com.accountabilitypet.openai"
ACCOUNT_NAME = "default"


def get_api_key() -> str | None:
    result = _run_security(
        [
            "find-generic-password",
            "-s",
            SERVICE_NAME,
            "-a",
            ACCOUNT_NAME,
            "-w",
        ]
    )
    if result.returncode != 0:
        return None
    key = result.stdout.strip()
    return key or None


def set_api_key(api_key: str) -> bool:
    if not api_key:
        return delete_api_key()
    result = _run_security(
        [
            "add-generic-password",
            "-U",
            "-s",
            SERVICE_NAME,
            "-a",
            ACCOUNT_NAME,
            "-w",
            api_key,
        ]
    )
    return result.returncode == 0


def delete_api_key() -> bool:
    result = _run_security(
        [
            "delete-generic-password",
            "-s",
            SERVICE_NAME,
            "-a",
            ACCOUNT_NAME,
        ]
    )
    return result.returncode == 0


def _run_security(args: list[str]) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            ["security", *args],
            capture_output=True,
            text=True,
            check=False,
            timeout=4,
        )
    except (FileNotFoundError, OSError, subprocess.TimeoutExpired):
        return subprocess.CompletedProcess(args, returncode=1, stdout="", stderr="")
