---
name: kb-fetch
description: >
  Fetch DevRev KB article list (external API only) for specified organization.
  Displays: display_id, artifact, source, type, artifact_id, bytes, language, path, created_date.
  language shows the article language field (e.g., ja-JP, en-US).
  Optionally downloads artifact bodies to kb_contents/.
  Requires org verification via pat-manager.
metadata:
  version: "1.2.0"
---

# DevRev KB 記事一覧取得スキル

## 概要

指定された organization のナレッジベース記事一覧を外部 API のみで取得し、整形して表示します。
オプションで artifact 本体（記事本文ファイル）もダウンロードできます。

## Path Resolution

`SKILL_DIR` = この `SKILL.md` と同じディレクトリ
- Example: `~/.devrev/computer/<identity>/skills/kb-fetch`

**出力ルート**: `SKILL_DIR/code/out/` (実行ごとに `out/YYYYMMDDhhmm/`)

## ワークフロー（Computer Agent が実行する手順）

### Step 0: PAT 取得（pat-manager スキル経由）

**CRITICAL**: 実行前に `pat-manager` スキルを読み、PAT を取得する。

```bash
python3 "${PAT_MANAGER_DIR}/scripts/pat_manager.py" get "<org-slug>"
```

`PAT_MANAGER_DIR` = `pat-manager` スキルのディレクトリ（通常は `${SKILL_DIR}/../pat-manager`）。

返り値は JSON。`token` フィールドの値を `DEVREV_PAT` として使う。

PAT が見つからない場合は `pat-manager` スキルの Web ダッシュボードで追加を促す。

### Step 1: ORG の特定

引数 `ORG:<slug>` が指定されていればそれを使う。未指定の場合はユーザーに確認する。
`pat-manager` の Step 0（ブラウザコンテキスト検出）で org が判明していればそれを使用。

### Step 2: 記事本体ダウンロードの確認（必須・デフォルト: いいえ）

**必ずユーザーに確認してから実行する。** 引数で明示されていない限り、デフォルトは「ダウンロードしない」。

> 「記事本体（artifact）もダウンロードしますか？（デフォルト: いいえ）
> ダウンロードすると `kb_contents/` に各記事のファイルが保存されます。」

- **「いいえ」または未回答** → `fetch` サービスで実行（記事一覧のみ）
- **「はい」** → `bodies` サービスで実行（記事一覧 + 本文ダウンロード）

### Step 3: 実行

```bash
cd "${SKILL_DIR}"

# 記事一覧のみ（デフォルト）
docker compose run --rm -e DEVREV_PAT="<token>" -e DEVREV_ORG=<slug> fetch

# 記事一覧 + 本文ダウンロード（ユーザーが「はい」と答えた場合）
docker compose run --rm -e DEVREV_PAT="<token>" -e DEVREV_ORG=<slug> bodies
```

## 実行前: ORG 確認（必須）

起動時に **`dev-orgs.get`** で `dev_slug` 一致を確認。不一致・未指定なら取得せず終了。

| 変数        | 説明                                      |
|-------------|-------------------------------------------|
| `DEVREV_ORG` | **必須**。期待する dev_slug              |
| `DEVREV_PAT` | **必須**。DevRev API の Personal Access Token |

## 出力フォーマット

### 記事一覧（常に出力）

```text
display_id    artifact         source             type           artifact_id                          bytes     language  path                    created_date
---------------------------------------------------------------------------------------------------------------------------------
KNOW-123      don:artifact:..  resource           text/plain     don:core:...                        12345     ja-JP     /path/to/file.txt      2026-06-01T10:00:00Z
KNOW-124      don:artifact:..  extracted_content  application/pdf don:core:...                       98765     en-US     /path/to/doc.pdf       2026-06-02T15:30:00Z
```

`language` は記事の言語設定（例: `ja-JP`, `en-US`）。値がない場合は `-`。

ファイル出力:

- `out/YYYYMMDDhhmm/articles_list.txt`
- `out/YYYYMMDDhhmm/articles_list.json`

### 記事本体（ダウンロード時のみ）

- `out/YYYYMMDDhhmm/kb_contents/ART_NNN.{txt|rt|pdf|...}` - 各記事のファイル
- `out/YYYYMMDDhhmm/fetch_article_bodies.txt` - 取得サマリ
- `out/YYYYMMDDhhmm/fetch_article_bodies.json` - 取得サマリ（JSON）

## 実行例

```
User: "kokuyo-poc-us の KB 記事一覧を取得して"
Agent: → pat-manager で PAT 取得
       → docker compose run ... fetch
       → 記事一覧を表示
```

## 依存関係

- pat-manager スキル（PAT 認証）
- Docker（推奨実行環境）
- Python 3.8+（Docker 内）

## セキュリティ

- PAT をコミットしない
- `.devrev_app_session` をコミットしない
- トークンをコマンドライン引数に含めない（環境変数経由）

## File Structure

```
kb-fetch/
├── SKILL.md
├── README.md
├── docker-compose.yml
└── code/
    ├── fetch_articles.py
    ├── fetch_article_bodies.py
    ├── devrev_api.py
    ├── article_artifact.py
    ├── fetch_config.py
    ├── manifest_utils.py
    └── out/              # 実行時生成（gitignore）
```
