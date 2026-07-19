# DevRev Computer Skills 開発ガイド

## 重要: スキル開発ルール

**開発場所**: `~/.devrev/computer/<identity>/skills/<name>/`（マスター）
**リポジトリ**: `devrev-fans/skills/<name>/`（コピー・公開用）

### 基本方針

このリポジトリは **公開用・バックアップ用** です。実際の開発は Computer の skills ディレクトリで行います。

**なぜこの方針なのか**:
- Computer skills ディレクトリで開発すれば、Computer Agent が即座に読み込み、すぐにテスト可能
- リポジトリ側を直接編集すると、マスターとの不整合が発生し混乱の元
- 一元管理でシンプルに保つ

---

## 開発ワークフロー

### Step 1: マスターで開発

```bash
# Computer identity を確認
ls ~/.devrev/computer/

# 作業ディレクトリに移動
cd ~/.devrev/computer/<identity>/skills/<name>

# 開発・編集・テスト（Computer Agent 上で）
```

### Step 2: セキュリティチェック（公開前必須）

```bash
cd devrev-fans
./scripts/security-check.sh
```

手動チェック項目:
- JWT トークン（`eyJ...`）が含まれていないか
- 個人パス（`/Users/username/` 以外の固有パス）が含まれていないか
- `.env`, `vault.json`, `code/out/` が含まれていないか

### Step 3: リポジトリへコピー

```bash
rsync -a --delete \
  --exclude='code/out/' \
  --exclude='evaluation_results.json' \
  --exclude='.env' \
  ~/.devrev/computer/<identity>/skills/<name>/ \
  devrev-fans/skills/<name>/
```

### Step 4: Git 差分確認

```bash
cd devrev-fans
git status
git diff skills/<name>/
```

### Step 5: コミット

Conventional Commits 形式でコミット:

```
feat(skills): add crawler-job for Computer
```

---

## 命名規則

### スキル名
- **プレフィックスなし**（Computer 規約）
- **形式**: `<機能名>`（kebab-case）
- **例**: `pat-manager`, `crawler-job`, `kb-fetch`

### frontmatter

```yaml
---
name: crawler-job
description: >
  スキルの説明（トリガー条件を含める）
metadata:
  version: "1.0.0"
---
```

**注意**: `version` はトップレベルに置かず `metadata.version` に配置する（Computer validator 準拠）。

---

## ファイル構造

```
<name>/
├── SKILL.md                    # スキル定義（必須）
├── README.md                   # 使い方ガイド（任意）
├── scripts/                    # Python CLI
├── references/                 # API ドキュメント
├── templates/                  # テンプレート
├── static/                     # Web UI 用 CSS/JS
├── requirements.txt            # Python 依存
└── docker-compose.yml          # Docker 実行（任意）
```

---

## Computer 固有の規約

### UI スキル

Web UI を提供するスキル（pat-manager 等）は Computer Shell 統合が必要:

```javascript
window.COMPUTER_APP = { name: 'PAT Manager', id: 'pat-manager' };
```

### PAT 認証

API スキルは `pat-manager` を認証基盤として使用:

```bash
python3 "${PAT_MANAGER_DIR}/scripts/pat_manager.py" get "<org>"
export DEVREV_PAT=...
export DEVREV_GATEWAY_URL=...
```

### ツール記述

Computer スキルでは具体的なツール名ではなく能力ベースで記述:

- Good: "Query the organization's data using available SQL tools"
- Bad: "Use mcp__devrev-agent-tools__execute_sql"

---

## 禁止事項

1. リポジトリ側を直接編集しない（マスターで開発）
2. 双方向同期しない（片方向コピーのみ）
3. セキュリティチェックをスキップしない
4. PAT / JWT / `.env` をコミットしない

---

## インストール（エンドユーザー向け）

```bash
git clone https://github.com/konchangakita-app/devrev-fans.git
cd devrev-fans
./scripts/install.sh pat-manager crawler-job kb-fetch
```

---

## 参照

- [migration-checklist.md](migration-checklist.md) — Claude Code からの移植チェックリスト
- [devrev/computer-skills](https://github.com/devrev/computer-skills) — 公式 Computer スキル
- [devrev-claude](https://github.com/konchangakita-app/devrev-claude) — Claude Code 向けスキル
