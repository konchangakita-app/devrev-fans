"""
公開 API: artifacts.locate + 本文ダウンロード → out/<run>/kb_contents/
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

from article_artifact import (
    artifact_id_from_article,
    artifact_summary_fields,
    artifact_txt_section_header,
    file_extension,
    format_artifact_fields_row,
)
from devrev_api import devrev_get, get_out_dir, out_relpath, write_result
from fetch_config import DIR_KB_CONTENTS, article_delay_sec
from manifest_utils import rel_files


def _safe_name(s: str) -> str:
    return re.sub(r'[<>:"/\\|?*]', "_", s)[:80].strip() or "unnamed"


def fetch_and_write_bodies(articles: list[dict]) -> dict:
    delay_sec = article_delay_sec()
    out_dir = get_out_dir()
    kb_dir = out_dir / DIR_KB_CONTENTS
    kb_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []
    skipped: list[dict] = []
    errors: list[dict] = []

    print(f"[INFO] [bodies] 本文取得 {len(articles)} 件（間隔 {delay_sec * 1000:.0f}ms）...")
    for i, article in enumerate(articles):
        if i > 0 and delay_sec > 0:
            time.sleep(delay_sec)

        display_id = article.get("display_id") or article.get("id") or ""
        title = (article.get("title") or "")[:60]
        artifact_id = artifact_id_from_article(article)

        if not artifact_id:
            skipped.append(
                {
                    "display_id": display_id,
                    "title": title,
                    "artifact": artifact_summary_fields(article),
                }
            )
            print(f"  [SKIP] {display_id}  （本文なし） {title}")
            continue

        try:
            q = urllib.parse.urlencode({"id": artifact_id})
            status, loc_body = devrev_get("artifacts.locate", query=q)
        except Exception as e:
            errors.append({"display_id": display_id, "error": str(e)})
            print(f"  [ERR]  {display_id}  locate: {e}")
            continue
        if status != 200:
            errors.append({"display_id": display_id, "error": f"locate {status}"})
            print(f"  [ERR]  {display_id}  locate status={status}")
            continue

        loc = json.loads(loc_body)
        url = (loc.get("url") or "").strip()
        if not url:
            errors.append({"display_id": display_id, "error": "no url"})
            continue

        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                body_bytes = resp.read()
        except Exception as e:
            errors.append({"display_id": display_id, "error": f"download: {e}"})
            print(f"  [ERR]  {display_id}  download: {e}")
            continue

        ext = file_extension(article)
        safe_id = _safe_name(display_id.replace("-", "_"))
        fname = f"{safe_id}.{ext}"
        path = kb_dir / fname
        path.write_bytes(body_bytes)

        af = artifact_summary_fields(article)
        rel = out_relpath(path)
        results.append(
            {
                "display_id": display_id,
                "title": title,
                "path": rel,
                "bytes": len(body_bytes),
                "saved_ext": ext,
                "artifact": af,
            }
        )
        print(f"  [OK]   {display_id}  {len(body_bytes)} bytes  {path}")

    lines = [
        "[OK] 公開 API 記事本文取得",
        "  endpoints: GET artifacts.locate + download URL",
        "",
        f"  取得: {len(results)} 件",
        f"  スキップ: {len(skipped)} 件",
        f"  エラー: {len(errors)} 件",
        f"  出力: {kb_dir}/",
        "",
        "取得した記事:",
    ]
    lines.extend(artifact_txt_section_header("bytes     path"))
    for r in results:
        trailing = f"{r['bytes']} bytes  {r['path']}"
        lines.append(
            format_artifact_fields_row(
                r["display_id"],
                r.get("artifact") or {},
                trailing=trailing,
            )
        )
    if skipped:
        lines.append("")
        lines.append("スキップ（artifact/extracted_content なし）:")
        for s in skipped:
            lines.append(
                format_artifact_fields_row(
                    s["display_id"],
                    s.get("artifact") or {},
                    trailing=(s.get("title") or "")[:24],
                )
            )
    if errors:
        lines.append("")
        lines.append("エラー:")
        for e in errors:
            lines.append(f"  {e['display_id']}  {e['error']}")

    text = "\n".join(lines)
    summary = {
        "api": "public",
        "endpoints": ["GET artifacts.locate", "GET artifact download URL"],
        "fetched": len(results),
        "skipped": len(skipped),
        "errors": len(errors),
        "kb_contents_dir": out_relpath(kb_dir),
        "results": results,
        "skipped_list": skipped,
        "errors_list": errors,
    }
    txt_path, json_path = write_result("fetch_article_bodies", text, summary)
    print(f"[INFO] [bodies] サマリ: {txt_path}")
    return {
        "ok": len(errors) == 0,
        "fetched": len(results),
        "skipped": len(skipped),
        "errors": len(errors),
        "kb_contents_dir": out_relpath(kb_dir),
        "files": rel_files([txt_path] + ([json_path] if json_path else [])),
    }
