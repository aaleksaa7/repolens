"""Filesystem analysis primitives for RepoLens."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

DEFAULT_IGNORES = {
    ".git", ".hg", ".svn", ".venv", "venv", "__pycache__",
    "node_modules", ".mypy_cache", ".pytest_cache", ".tox",
    "dist", "build", ".next",
}
TODO_MARKERS = ("TODO", "FIXME", "XXX")


def analyze_project(
    root: str | Path,
    *,
    max_file_size: int = 1_000_000,
    ignore: set[str] | None = None,
) -> dict[str, Any]:
    """Analyze files beneath *root* and return a JSON-serializable report.

    Symlinks and common generated/dependency directories are skipped. Text
    files larger than max_file_size are counted but not scanned for markers.
    """
    base = Path(root).expanduser().resolve()
    if not base.exists():
        raise FileNotFoundError(f"Project path does not exist: {base}")
    if not base.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {base}")
    if max_file_size < 0:
        raise ValueError("max_file_size must be zero or greater")

    ignored = DEFAULT_IGNORES | (ignore or set())
    extension_counts: Counter[str] = Counter()
    files: list[dict[str, Any]] = []
    markers: list[dict[str, Any]] = []
    total_bytes = 0
    scanned_files = 0

    for path in sorted(base.rglob("*")):
        relative = path.relative_to(base)
        if any(part in ignored for part in relative.parts):
            continue
        if path.is_symlink() or not path.is_file():
            continue

        try:
            size = path.stat().st_size
        except OSError:
            continue

        extension = path.suffix.lower() or "[no extension]"
        extension_counts[extension] += 1
        total_bytes += size
        files.append({"path": relative.as_posix(), "size_bytes": size})

        if size > max_file_size:
            continue
        try:
            raw = path.read_bytes()
            if b"\x00" in raw:
                continue
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        scanned_files += 1
        for line_number, line in enumerate(text.splitlines(), start=1):
            for marker in TODO_MARKERS:
                if marker in line:
                    markers.append({
                        "marker": marker,
                        "path": relative.as_posix(),
                        "line": line_number,
                        "text": line.strip()[:240],
                    })

    files.sort(key=lambda item: item["path"])
    markers.sort(key=lambda item: (item["path"], item["line"], item["marker"]))

    return {
        "root": str(base),
        "summary": {
            "file_count": len(files),
            "scanned_text_files": scanned_files,
            "total_size_bytes": total_bytes,
            "extension_counts": dict(sorted(extension_counts.items())),
            "marker_count": len(markers),
        },
        "files": files,
        "markers": markers,
    }
