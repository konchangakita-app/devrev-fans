"""
DevRev API 共通: 認証付き GET/POST リクエスト、実行結果のファイル出力。

環境変数:
  DEVREV_PAT, DEVREV_API_BASE（任意）, OUT_SUBDIR（任意）
"""
from __future__ import annotations

import json
import os
import ssl
import urllib.request
from datetime import datetime
from pathlib import Path

_CODE_DIR = Path(__file__).resolve().parent


def _resolve_out_base() -> Path:
    """出力ルートディレクトリを決定"""
    explicit = os.environ.get("DEVREV_KB_FETCH_OUT", "").strip()
    if explicit:
        return Path(explicit).resolve()

    skill_root = _CODE_DIR.parent
    if (skill_root / "SKILL.md").is_file():
        return skill_root / "code" / "out"

    return Path.cwd() / "out"


OUT_BASE = _resolve_out_base()


def _get_out_subdir() -> str:
    """今回の実行用サブディレクトリ名（YYYYMMDDhhmm）"""
    sub = os.environ.get("OUT_SUBDIR", "").strip()
    if not sub:
        sub = datetime.now().strftime("%Y%m%d%H%M")
        os.environ["OUT_SUBDIR"] = sub
    return sub


def get_out_base() -> Path:
    """出力ルート（スキル配下 code/out/）"""
    return OUT_BASE


def get_out_dir() -> Path:
    """1 回の実行ディレクトリ（out/YYYYMMDDhhmm）"""
    return get_out_base() / _get_out_subdir()


def out_relpath(path: str | Path) -> str:
    """manifest 用: out/ 基準の相対パス（POSIX）"""
    p = Path(path) if not isinstance(path, Path) else path
    if not p.is_absolute():
        return str(p).replace("\\", "/")
    try:
        return p.relative_to(get_out_base()).as_posix()
    except ValueError:
        return str(p).replace("\\", "/")


def ensure_out_dir() -> None:
    """出力ディレクトリを作成"""
    get_out_dir().mkdir(parents=True, exist_ok=True)


def write_result(
    name: str,
    text: str,
    data: object = None,
    *,
    subdir: str = "",
) -> tuple[Path, Path | None]:
    """
    実行結果を out/<run>/[subdir]/ に書き出す。
    戻り値: (txt_path, json_path_or_none) — 絶対パス
    """
    ensure_out_dir()
    out_dir = get_out_dir()
    if subdir:
        out_dir = out_dir / subdir
        out_dir.mkdir(parents=True, exist_ok=True)

    path_txt = out_dir / f"{name}.txt"
    path_txt.write_text(text, encoding="utf-8")

    path_json = None
    if data is not None:
        path_json = out_dir / f"{name}.json"
        path_json.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

    return path_txt, path_json


def write_manifest(data: dict) -> Path:
    """run_manifest.json を out/<run>/ に書き出す"""
    ensure_out_dir()
    path = get_out_dir() / "run_manifest.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


DEVREV_API_BASE = os.environ.get("DEVREV_API_BASE", "https://api.devrev.ai").rstrip("/")


def get_pat() -> str:
    """環境変数から PAT を取得"""
    return os.environ.get("DEVREV_PAT", "").strip()


def devrev_get(path: str, query: str = "") -> tuple[int, str]:
    """DevRev API への GET リクエスト"""
    pat = get_pat()
    if not pat:
        raise ValueError("環境変数 DEVREV_PAT が未設定です")

    url = f"{DEVREV_API_BASE}/{path}"
    if query:
        url = f"{url}?{query}"

    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", f"Bearer {pat}")

    with urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()) as res:
        return res.status, res.read().decode()


def devrev_post(path: str, body: dict) -> tuple[int, str]:
    """DevRev API への POST リクエスト"""
    pat = get_pat()
    if not pat:
        raise ValueError("環境変数 DEVREV_PAT が未設定です")

    url = f"{DEVREV_API_BASE}/{path}"
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {pat}")
    req.add_header("Content-Type", "application/json")

    with urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()) as res:
        return res.status, res.read().decode()
