"""Subprocess code sandbox with timeout (Phase E — local dev; Docker in production)."""

from __future__ import annotations

import asyncio
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


_BLOCKED_PYTHON = re.compile(
    r"\b(import\s+(os|subprocess|shutil|socket|pathlib)|__import__|open\s*\(|eval\s*\(|exec\s*\()",
    re.IGNORECASE,
)


@dataclass
class SandboxResult:
    stdout: str
    stderr: str
    exit_code: int
    execution_ms: int


def _validate_python(source: str) -> str | None:
    if _BLOCKED_PYTHON.search(source):
        return "Blocked import or operation for sandbox safety"
    return None


async def run_code(
    language: str,
    source_code: str,
    *,
    stdin: str = "",
    timeout_seconds: int = 5,
) -> SandboxResult:
    if language == "python":
        blocked = _validate_python(source_code)
        if blocked:
            return SandboxResult(stdout="", stderr=blocked, exit_code=1, execution_ms=0)
        return await _run_python(source_code, stdin=stdin, timeout_seconds=timeout_seconds)
    if language == "javascript":
        return await _run_javascript(source_code, stdin=stdin, timeout_seconds=timeout_seconds)
    return SandboxResult(stdout="", stderr=f"Unsupported language: {language}", exit_code=1, execution_ms=0)


async def _run_python(source: str, *, stdin: str, timeout_seconds: int) -> SandboxResult:
    import time

    started = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "main.py"
        path.write_text(source, encoding="utf-8")

        proc = await asyncio.create_subprocess_exec(
            sys.executable,
            str(path),
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout_b, stderr_b = await asyncio.wait_for(
                proc.communicate(stdin.encode("utf-8") if stdin else None),
                timeout=timeout_seconds,
            )
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            elapsed = int((time.perf_counter() - started) * 1000)
            return SandboxResult(
                stdout="",
                stderr=f"Execution timed out after {timeout_seconds}s",
                exit_code=124,
                execution_ms=elapsed,
            )

        elapsed = int((time.perf_counter() - started) * 1000)
        return SandboxResult(
            stdout=stdout_b.decode("utf-8", errors="replace"),
            stderr=stderr_b.decode("utf-8", errors="replace"),
            exit_code=int(proc.returncode or 0),
            execution_ms=elapsed,
        )


async def _run_javascript(source: str, *, stdin: str, timeout_seconds: int) -> SandboxResult:
    import time

    node = shutil.which("node")
    if not node:
        return SandboxResult(
            stdout="",
            stderr="Node.js not installed — JavaScript execution unavailable",
            exit_code=127,
            execution_ms=0,
        )

    started = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "main.js"
        path.write_text(source, encoding="utf-8")

        proc = await asyncio.create_subprocess_exec(
            node,
            str(path),
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout_b, stderr_b = await asyncio.wait_for(
                proc.communicate(stdin.encode("utf-8") if stdin else None),
                timeout=timeout_seconds,
            )
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            elapsed = int((time.perf_counter() - started) * 1000)
            return SandboxResult(
                stdout="",
                stderr=f"Execution timed out after {timeout_seconds}s",
                exit_code=124,
                execution_ms=elapsed,
            )

        elapsed = int((time.perf_counter() - started) * 1000)
        return SandboxResult(
            stdout=stdout_b.decode("utf-8", errors="replace"),
            stderr=stderr_b.decode("utf-8", errors="replace"),
            exit_code=int(proc.returncode or 0),
            execution_ms=elapsed,
        )
