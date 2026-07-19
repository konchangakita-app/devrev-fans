"""
取得ソースと出力パスの設定。
"""
from __future__ import annotations

import os

DIR_KB_CONTENTS = "kb_contents"  # out/<run>/kb_contents/


def article_delay_sec() -> float:
    """FETCH_ARTICLE_DELAY_MS（ミリ秒）→ 秒。未設定時は 150ms。"""
    raw = os.environ.get("FETCH_ARTICLE_DELAY_MS", "").strip()
    if not raw:
        return 0.15
    try:
        return max(0, int(raw)) / 1000.0
    except ValueError:
        return 0.15
