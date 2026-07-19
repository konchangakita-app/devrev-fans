# DevRev KB 記事一覧取得スキル

指定された organization の DevRev ナレッジベース記事一覧を外部 API のみで取得し、整形して表示するスキルです。

## 機能

- 外部 API (`GET articles.list`) のみを使用
- PAT の org 確認を pat-manager で実施
- 以下の情報を表形式で出力:
  - `display_id` - 記事の表示ID
  - `artifact` - artifact の display_id
  - `source` - artifact のソース (resource / extracted_content)
  - `type` - ファイルタイプ (MIME type)
  - `artifact_id` - artifact ID
  - `bytes` - ファイルサイズ
  - `path` - ファイルパス
  - `created_date` - 作成日時 (ISO8601)
- JSON 形式での元データ保存

## 前提条件

- Docker と Docker Compose がインストールされていること
- pat-manager スキルが `~/.devrev/computer/<identity>/skills/pat-manager` に存在すること
- DevRev API の Personal Access Token (PAT) が設定済みであること

## 使い方

### Computer Agent から

```
User: "your-org-slug の KB 記事一覧を取得して"
```

Agent は pat-manager で PAT を取得し、Docker Compose で実行します。

### Docker Compose で直接実行

```bash
# PAT を pat-manager から取得
VAULT_ENTRY=$(python3 ~/.devrev/computer/<identity>/skills/pat-manager/scripts/pat_manager.py get your-org-slug)
export DEVREV_PAT=$(echo "$VAULT_ENTRY" | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")

# スキル実行
cd ~/.devrev/computer/<identity>/skills/kb-fetch
docker compose run --rm \
  -e DEVREV_PAT="$DEVREV_PAT" \
  -e DEVREV_ORG=your-org-slug \
  fetch
```

## 出力例

### コンソール出力

```
[OK] DevRev KB 記事一覧
  endpoint: GET articles.list
  count: 42

display_id    artifact         source             type           artifact_id                          bytes     path                    created_date
------------------------------------------------------------------------------------------------------------------------------------------------------
KNOW-123      don:artifact:..  resource           text/plain     don:core:...                        12345     /path/to/file.txt      2026-06-01T10:00:00Z
...
```

### ファイル出力

実行結果は `code/out/YYYYMMDDhhmm/` に保存されます:

- `articles_list.txt` - 上記のテーブル形式のテキスト
- `articles_list.json` - 元データの JSON 形式

## 環境変数

| 変数 | 説明 | 必須 |
|------|------|------|
| `DEVREV_PAT` | DevRev API の Personal Access Token | ✓ |
| `DEVREV_ORG` | 対象組織の dev_slug | ✓ |
| `DEVREV_API_BASE` | API ベース URL (デフォルト: https://app.devrev.ai/api/gateway/internal) | - |

## トラブルシューティング

### ORG 確認エラー

→ pat-manager で接続確認を実施してください

### PAT 未設定エラー

→ pat-manager スキルの Web ダッシュボードで PAT を登録してください

## セキュリティ

- PAT や `.devrev_app_session` をコミットしないこと
- PAT は環境変数経由で渡すこと
- 出力ファイルに機密情報が含まれる可能性があるため、取り扱いに注意すること

## ライセンス

MIT
