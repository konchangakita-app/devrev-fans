#!/usr/bin/env python3
"""
DevRev KB 記事一覧取得メインスクリプト

環境変数:
  DEVREV_PAT      - DevRev Personal Access Token (必須)
  DEVREV_ORG      - 対象組織の dev_slug (必須)
  DEVREV_API_BASE - API ベースURL (任意、デフォルト: https://api.devrev.ai)
  FETCH_BODIES    - 1 を設定すると artifact 本文もダウンロード (任意)
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse

from article_artifact import (
    extract_article_row,
    format_table_header,
    format_table_row,
    format_table_separator,
)
from devrev_api import devrev_get, get_pat, write_result


def verify_org(pat: str, expected_org: str) -> bool:
    """
    PAT が指定された org 向けか dev-orgs.get API で確認

    Returns:
        True if verified, False otherwise
    """
    print("[INFO] === ORG 確認 ===")
    print(f"[INFO] 期待 dev_slug: {expected_org!r}")

    try:
        # dev-orgs.get API を呼び出して組織情報を取得
        status, body = devrev_get("dev-orgs.get")
        if status != 200:
            print(f"[ERROR] dev-orgs.get API エラー: HTTP {status}", file=sys.stderr)
            return False

        data = json.loads(body)
        dev_org = data.get("dev_org", {})
        actual_slug = dev_org.get("dev_slug", "")

        print(f"[INFO] 実際 dev_slug: {actual_slug!r}")

        if actual_slug != expected_org:
            print(f"[ERROR] ORG が一致しません: 期待={expected_org!r}, 実際={actual_slug!r}", file=sys.stderr)
            print("[INFO] =================")
            return False

        print(f"[INFO] ORG 確認 OK: {actual_slug}")
        print("[INFO] =================")
        return True

    except Exception as e:
        print(f"[ERROR] ORG 確認に失敗: {e}", file=sys.stderr)
        print("[INFO] =================")
        return False


def fetch_all_articles() -> list[dict]:
    """
    GET articles.list で全記事を取得（カーソルページング）

    Returns:
        記事オブジェクトのリスト
    """
    all_articles: list[dict] = []
    cursor = ""
    limit = 100

    print("[INFO] 記事一覧を取得中...")

    while True:
        query = f"limit={limit}"
        if cursor:
            query += f"&cursor={urllib.parse.quote(cursor)}"

        status, body = devrev_get("articles.list", query=query)

        if status != 200:
            raise RuntimeError(f"articles.list エラー: HTTP {status} — {body[:500]}")

        data = json.loads(body)
        articles = data.get("articles", [])
        all_articles.extend(articles)

        next_cursor = (data.get("next_cursor") or "").strip()
        if not next_cursor or not articles:
            break

        cursor = next_cursor
        time.sleep(0.2)  # レート制限対策

    print(f"[INFO] 取得完了: {len(all_articles)} 件")
    return all_articles


def format_articles_table(articles: list[dict]) -> str:
    """
    記事一覧をテーブル形式でフォーマット

    Returns:
        フォーマットされたテキスト
    """
    lines = [
        "[OK] DevRev KB 記事一覧",
        f"  endpoint: GET articles.list",
        f"  count: {len(articles)}",
        "",
        format_table_header(),
        format_table_separator(),
    ]

    for article in articles:
        row = extract_article_row(article)
        lines.append(format_table_row(row))

    return "\n".join(lines)


def main() -> int:
    """メイン処理"""
    # 環境変数チェック
    pat = get_pat()
    if not pat:
        print("[ERROR] 環境変数 DEVREV_PAT が未設定です", file=sys.stderr)
        return 1

    expected_org = os.environ.get("DEVREV_ORG", "").strip()
    if not expected_org:
        print("[ERROR] 環境変数 DEVREV_ORG が未設定です", file=sys.stderr)
        print("  例: DEVREV_ORG=kokuyo-poc-us", file=sys.stderr)
        return 1

    # ORG 確認
    print(f"[INFO] 対象 ORG: {expected_org}")
    if not verify_org(pat, expected_org):
        print("[ERROR] ORG の検証に失敗しました", file=sys.stderr)
        print("  pat-manager で接続確認を実施してください", file=sys.stderr)
        return 2

    # 記事一覧取得
    try:
        articles = fetch_all_articles()
    except Exception as e:
        print(f"[ERROR] 記事取得に失敗: {e}", file=sys.stderr)
        return 3

    # フォーマット
    text_output = format_articles_table(articles)
    print("\n" + text_output)

    # ファイル保存
    try:
        payload = {
            "api": "public",
            "endpoint": "GET articles.list",
            "org": expected_org,
            "article_count": len(articles),
            "articles": articles,
        }
        txt_path, json_path = write_result("articles_list", text_output, payload)
        print(f"\n[INFO] 保存完了:")
        print(f"  TXT:  {txt_path}")
        if json_path:
            print(f"  JSON: {json_path}")
    except Exception as e:
        print(f"[WARN] ファイル保存に失敗: {e}", file=sys.stderr)
        return 4

    # artifact 本文ダウンロード（FETCH_BODIES=1 のとき）
    if os.environ.get("FETCH_BODIES", "").strip() in ("1", "true", "yes"):
        print("\n[INFO] FETCH_BODIES=1 → artifact 本文をダウンロードします")
        try:
            from fetch_article_bodies import fetch_and_write_bodies
            fetch_and_write_bodies(articles)
        except Exception as e:
            print(f"[ERR] 本文ダウンロードに失敗: {e}", file=sys.stderr)
            return 5

    return 0


if __name__ == "__main__":
    sys.exit(main())
