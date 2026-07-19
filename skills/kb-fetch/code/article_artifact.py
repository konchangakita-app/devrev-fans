"""
記事オブジェクトから artifact 情報を取り出し、表示用にフォーマット。
"""
from __future__ import annotations

import os
from datetime import datetime

# MIME type（部分一致可）→ 拡張子（ドットなし）
_MIME_TO_EXT: tuple[tuple[str, str], ...] = (
    ("text/plain", "txt"),
    ("devrev/rt", "rt"),
    ("application/pdf", "pdf"),
    ("image/jpeg", "jpg"),
    ("image/jpg", "jpg"),
    ("image/png", "png"),
    ("image/gif", "gif"),
    ("image/webp", "webp"),
    ("image/svg+xml", "svg"),
    ("text/html", "html"),
    ("text/markdown", "md"),
    ("text/csv", "csv"),
    ("application/json", "json"),
    ("application/xml", "xml"),
    ("text/xml", "xml"),
    ("application/zip", "zip"),
    ("application/msword", "doc"),
    ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"),
    ("application/vnd.ms-excel", "xls"),
    ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "xlsx"),
    ("application/vnd.ms-powerpoint", "ppt"),
    ("application/vnd.openxmlformats-officedocument.presentationml.presentation", "pptx"),
)


def _artifact_dict(entry: dict | str | None) -> dict | None:
    if isinstance(entry, dict):
        return entry
    if isinstance(entry, str) and entry.strip():
        return {"id": entry.strip()}
    return None


def primary_artifact(article: dict) -> tuple[dict | None, str]:
    """
    本文取得と同じ優先順位で artifact を返す。
    戻り値: (artifact dict, source) — source は resource / extracted_content / 空
    """
    resource = article.get("resource") or {}
    arts = resource.get("artifacts") if isinstance(resource.get("artifacts"), list) else []
    if arts:
        art = _artifact_dict(arts[0])
        if art:
            return art, "resource"

    extracted = article.get("extracted_content") or []
    if extracted:
        art = _artifact_dict(extracted[0])
        if art:
            return art, "extracted_content"

    return None, ""


def get_file_size(artifact: dict) -> int:
    """artifact から file.size (bytes) を取得"""
    file_info = artifact.get("file") if isinstance(artifact.get("file"), dict) else {}
    size = file_info.get("size")
    return int(size) if isinstance(size, (int, str)) and str(size).isdigit() else 0


def get_file_type(artifact: dict) -> str:
    """artifact から file.type (MIME type) を取得"""
    file_info = artifact.get("file") if isinstance(artifact.get("file"), dict) else {}
    return str(file_info.get("type") or "-")[:20]


def get_file_path(artifact: dict) -> str:
    """artifact から file.name (path) を取得"""
    file_info = artifact.get("file") if isinstance(artifact.get("file"), dict) else {}
    return str(file_info.get("name") or "-")


def format_created_date(article: dict) -> str:
    """作成日時を ISO8601 フォーマットで取得"""
    created = article.get("created_date")
    if not created:
        return "-"

    # ISO8601 文字列をそのまま返す（既にフォーマット済み）
    if isinstance(created, str):
        return created

    # タイムスタンプの場合は変換
    try:
        if isinstance(created, (int, float)):
            return datetime.fromtimestamp(created).isoformat() + "Z"
    except (ValueError, OSError):
        pass

    return str(created)


def get_language(article: dict) -> str:
    """language フィールドを取得（例: ja-JP, en-US）。なければ '-'。"""
    lang = article.get("language")
    if not lang or not str(lang).strip():
        return "-"
    return str(lang).strip()[:8]


def extract_article_row(article: dict) -> dict:
    """
    1記事から表示用の情報を抽出

    Returns:
        {
            "display_id": str,
            "artifact_display_id": str,
            "source": str,
            "type": str,
            "artifact_id": str,
            "bytes": int,
            "language": str,
            "path": str,
            "created_date": str
        }
    """
    display_id = str(article.get("display_id", "-"))
    art, source = primary_artifact(article)

    if not art:
        return {
            "display_id": display_id,
            "artifact_display_id": "-",
            "source": "-",
            "type": "-",
            "artifact_id": "-",
            "bytes": 0,
            "language": get_language(article),
            "path": "-",
            "created_date": format_created_date(article),
        }

    artifact_disp = str(art.get("display_id") or "-")[:16]
    artifact_id = str(art.get("id") or "-")
    if len(artifact_id) > 36:
        artifact_id = "..." + artifact_id[-33:]

    return {
        "display_id": display_id,
        "artifact_display_id": artifact_disp,
        "source": source or "-",
        "type": get_file_type(art),
        "artifact_id": artifact_id,
        "bytes": get_file_size(art),
        "language": get_language(article),
        "path": get_file_path(art),
        "created_date": format_created_date(article),
    }


def format_table_row(row: dict) -> str:
    """1行のデータをテーブル形式にフォーマット"""
    return (
        f"{row['display_id']:<12} "
        f"{row['artifact_display_id']:<16} "
        f"{row['source']:<18} "
        f"{row['type']:<14} "
        f"{row['artifact_id']:<36} "
        f"{row['bytes']:>9} "
        f"{row['language']:<9} "
        f"{row['path']:<23} "
        f"{row['created_date']}"
    )


def format_table_header() -> str:
    """テーブルヘッダーを返す"""
    return (
        "display_id    artifact         source             type           "
        "artifact_id                          bytes     language  path                    created_date"
    )


def format_table_separator() -> str:
    """テーブル区切り線を返す"""
    return "-" * 161


# ── artifact 本文取得用ユーティリティ ──────────────────────────────────────

def extension_from_mime(mime: str) -> str | None:
    """file.type から拡張子を推測。未対応なら None。"""
    mime = (mime or "").strip().lower()
    if not mime:
        return None
    for needle, ext in _MIME_TO_EXT:
        if needle in mime:
            return ext
    if "rt" in mime or "devrev" in mime:
        return "rt"
    if "plain" in mime:
        return "txt"
    if "/" in mime:
        subtype = mime.split("/", 1)[1].split("+", 1)[0].strip()
        if subtype and subtype.isalnum() and len(subtype) <= 8:
            return subtype
    return None


def extension_from_filename(name: str) -> str | None:
    """file.name の拡張子（例: report.pdf → pdf）。"""
    base = os.path.basename((name or "").strip())
    if "." not in base:
        return None
    ext = base.rsplit(".", 1)[-1].lower()
    if ext.isalnum() and 1 <= len(ext) <= 8:
        return ext
    return None


def extension_from_artifact(art: dict) -> str:
    """artifact の file.type / file.name から保存用拡張子を決める。"""
    file_info = art.get("file") if isinstance(art.get("file"), dict) else {}
    mime = (file_info.get("type") or "").strip()
    name = (file_info.get("name") or "").strip()
    ext = extension_from_mime(mime)
    if ext:
        return ext
    ext = extension_from_filename(name)
    if ext:
        return ext
    return "bin"


def file_extension(article: dict) -> str:
    """記事の primary artifact から保存用拡張子。"""
    art, _ = primary_artifact(article)
    if art:
        return extension_from_artifact(art)
    return "bin"


def artifact_id_from_article(article: dict) -> str | None:
    """記事の primary artifact ID を返す。なければ None。"""
    art, _ = primary_artifact(article)
    if not art:
        return None
    aid = art.get("id")
    return aid if isinstance(aid, str) and aid.strip() else None


def artifact_summary_fields(article: dict) -> dict[str, str]:
    """txt 一覧用の artifact 列。"""
    art, source = primary_artifact(article)
    if not art:
        return {
            "artifact_display_id": "-",
            "artifact_source": "-",
            "artifact_type": "-",
            "artifact_id": "-",
        }
    file_info = art.get("file") if isinstance(art.get("file"), dict) else {}
    file_type = (file_info.get("type") or "-")[:20]
    disp = str(art.get("display_id") or "-")[:16]
    aid = str(art.get("id") or "-")
    if len(aid) > 36:
        aid = "..." + aid[-33:]
    return {
        "artifact_display_id": disp,
        "artifact_source": source or "-",
        "artifact_type": file_type,
        "artifact_id": aid,
    }


ARTIFACT_SELECTION_NOTE = (
    "  artifact: resource.artifacts 優先、なければ extracted_content[0]"
)

ARTIFACT_TXT_COLUMN_HEADER = (
    "  display_id    artifact         source             type           artifact_id"
)

ARTIFACT_TXT_SEPARATOR = "  " + "-" * 110


def artifact_txt_section_header(extra_columns: str = "title") -> list[str]:
    """記事一覧 txt 用の artifact 列ヘッダー行。"""
    return [
        ARTIFACT_SELECTION_NOTE,
        "",
        f"{ARTIFACT_TXT_COLUMN_HEADER}  {extra_columns}",
        ARTIFACT_TXT_SEPARATOR,
    ]


def format_artifact_fields_row(
    display_id: str,
    af: dict[str, str],
    *,
    trailing: str = "",
) -> str:
    """artifact_summary_fields の結果を txt 1 行にする。"""
    return (
        f"  {display_id:<12} {af.get('artifact_display_id', '-'):<16} "
        f"{af.get('artifact_source', '-'):<18} {af.get('artifact_type', '-'):<14} "
        f"{af.get('artifact_id', '-'):<36} {trailing}"
    )
