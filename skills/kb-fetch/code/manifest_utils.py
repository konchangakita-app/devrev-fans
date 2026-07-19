"""
run_manifest.json 用のユーティリティ。
"""
from __future__ import annotations

from pathlib import Path

from devrev_api import out_relpath


def rel_files(paths: list[Path | str]) -> list[str]:
    """パスリストを out/ 基準の相対パスに変換。"""
    return [out_relpath(p) for p in paths if p]
