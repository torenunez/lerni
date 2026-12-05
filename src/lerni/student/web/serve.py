"""Run the student app on the home server."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

MODEL_ENV = "LERNI_CLAUDE_MODEL"
TAGGER_ENV = "LERNI_TAGGER_MODEL"
SUPERVISED_ENV = "LERNI_SUPERVISED_CHAT_MODEL"  # the switch back, with no code change


def _claude_chat(usage: Any = None, supervised: bool = False) -> Any:
    """Return the Claude Code chat model for Chat (or supervised Chat) if the CLI is installed,
    else ``None``."""
    from lerni.student.adapters.claude_code import (
        DEFAULT_MODEL,
        DEFAULT_SUPERVISED_MODEL,
        ClaudeCodeChat,
        claude_cli_available,
    )

    if not claude_cli_available():
        return None
    env, default = (SUPERVISED_ENV, DEFAULT_SUPERVISED_MODEL) if supervised else (
        MODEL_ENV, DEFAULT_MODEL)
    return ClaudeCodeChat(model=os.environ.get(env, default), usage=usage)


def _claude_tagger(usage: Any = None) -> Any:
    """Return the Claude Code tagger if the CLI is installed, else ``None``."""
    from lerni.student.adapters.claude_code import (
        DEFAULT_TAGGER_MODEL,
        ClaudeCodeTagger,
        claude_cli_available,
    )

    if not claude_cli_available():
        return None
    return ClaudeCodeTagger(model=os.environ.get(TAGGER_ENV, DEFAULT_TAGGER_MODEL), usage=usage)


def _claude_quizzer(usage: Any = None) -> Any:
    """Return the Claude Code race-question writer if the CLI is installed, else ``None``."""
    from lerni.student.adapters.claude_code import (
        DEFAULT_TAGGER_MODEL,
        ClaudeCodeQuizzer,
        claude_cli_available,
    )

    if not claude_cli_available():
        return None
    return ClaudeCodeQuizzer(model=os.environ.get(TAGGER_ENV, DEFAULT_TAGGER_MODEL), usage=usage)


def _claude_uploader(usage: Any = None) -> Any:
    """Return the Claude Code uploader if the CLI is installed, else ``None``."""
    from lerni.student.adapters.claude_code import (
        DEFAULT_MODEL,
        ClaudeCodeUploader,
        claude_cli_available,
    )

    if not claude_cli_available():
        return None
    return ClaudeCodeUploader(model=os.environ.get(MODEL_ENV, DEFAULT_MODEL), usage=usage)


def _speech() -> tuple[Any, str]:
    """Return the Mac's speech for Hold to talk, or ``None`` and why it's off."""
    from lerni.student.adapters.mac_speech import mac_speech_from_env

    return mac_speech_from_env()


def _embedder() -> tuple[Any, str]:
    """Return local embeddings for race checks by meaning, or ``None`` and why they're off."""
    from lerni.student.adapters.llama_embed import embedder_from_env

    return embedder_from_env()


def running_version() -> str:
    """Which code is running: ``"v<version> · <branch> @ <commit>, <date>"``."""
    import subprocess
    import tomllib
    from importlib import metadata

    here = Path(__file__).resolve().parent
    try:
        # the checkout's pyproject.toml, so a bump shows without reinstalling
        pyproject = here.parents[3] / "pyproject.toml"
        version = "v" + tomllib.loads(pyproject.read_text())["project"]["version"]
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        version = "v" + metadata.version("lerni")  # installed without the checkout
    try:
        # the checkout this code runs from, as git sees it
        out = subprocess.run(
            ["git", "-C", str(here), "log", "-1", "--format=%h %cs"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        ).stdout.split()
        branch = subprocess.run(
            ["git", "-C", str(here), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        ).stdout.strip()
        return f"{version} · {branch} @ {out[0]}, {out[1]}"
    except (OSError, subprocess.SubprocessError, IndexError):
        return version  # installed without git


def serve(
    host: str, port: int, cert: Path | None = None, key: Path | None = None, label: str = ""
) -> None:
    """Start the student app and block until it stops.

    Args:
        host: Address to bind. ``0.0.0.0`` lets the iPad and other devices on
            the home network reach it.
        port: Port to listen on.
        cert: The HTTPS certificate (from mkcert); with ``key``, serves HTTPS.
        key: The certificate's private key.
        label: Shown on every page (e.g. "Development"); empty for production.

    Raises:
        ValueError: Only one of ``cert`` and ``key``, or a file that doesn't exist.
    """
    # check the HTTPS files before anything starts
    if (cert is None) != (key is None):
        raise ValueError("HTTPS needs both --cert and --key.")
    for path in (cert, key):
        if path is not None and not path.is_file():
            raise ValueError(f"No such file: {path}")
    scheme = "https" if cert else "http"

    import uvicorn

    from lerni.student.jsonfiles import private
    from lerni.student.meter import UsageLog
    from lerni.student.students import StudentStore, default_data_dir
    from lerni.student.usage import Usage
    from lerni.student.web.app import build_app

    os.umask(0o077)  # every file the server writes is this account's only
    private(default_data_dir())  # and the ones written before v3.34
    usage = Usage()  # one for every Claude call: the warning and the pause
    usage.log = UsageLog(default_data_dir())  # the usage meter (v4.12): numbers only
    (speech, why_off), chat, tagger = _speech(), _claude_chat(usage), _claude_tagger(usage)
    embedder, why_words = _embedder()
    version = running_version()
    app = build_app(
        chat_model=chat,
        supervised_chat_model=_claude_chat(usage, supervised=True),  # its own setting (v4.27)
        tagger=tagger,
        uploader=_claude_uploader(usage),
        quizzer=_claude_quizzer(usage),
        label=label,
        version=version,
        speech=speech,
        usage=usage,
        embedder=embedder,
    )
    print(f"Running:  {version}", flush=True)
    print(f"Sign in:  {scheme}://<this-computer>:{port}/", flush=True)
    if not any(s.educator for s in StudentStore().list_students()):
        print(
            "No educator yet: lerni student add USERNAME --name NAME --kind independent --educator",
            flush=True,
        )
    status = (
        f"on ({chat.model}; the map with {tagger.model})"
        if chat
        else "off (the claude CLI isn't installed)"
    )
    print(f"Chat, the interest map, and Upload with Claude: {status}", flush=True)
    print(
        "Voice (hold to talk): "
        + ("on" if speech else f"off ({why_off})"),
        flush=True,
    )
    print("Race checks by meaning: " + ("on" if embedder else f"off ({why_words})"), flush=True)
    print("Conversation logs (kept): lerni logs", flush=True)
    print("Private: home network or tailnet only. Press Ctrl-C to stop.", flush=True)
    # Gradio keeps each open page connected; without a time limit, Ctrl-C waits forever
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="warning",
        access_log=False,
        timeout_graceful_shutdown=3,
        ssl_certfile=str(cert) if cert else None,  # HTTPS when both files are given
        ssl_keyfile=str(key) if key else None,
    )
