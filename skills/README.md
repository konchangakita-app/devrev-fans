# DevRev Computer Skills

DevRev Computer Agent 向けスキル集。

## スキル依存関係

```
pat-manager (認証基盤)
    ├── crawler-job (Web Crawler Job CRUD)
    └── kb-fetch (KB 記事一覧・本文取得)
```

## スキル詳細

### pat-manager

DevRev Personal Access Token (PAT) を暗号化して保管・取得する基盤スキル。
他のすべての API スキルがこのスキルに依存します。

- Vault: `~/.config/devrev-pat-vault/vault.json`
- Web UI: `http://localhost:19847`
- イベントログ: `~/.config/computer-events/events.jsonl`

### crawler-job

DevRev Web Crawler Job の作成・一覧表示・制御（pause/resume/abort）。
Knowledge Base 記事の自動収集に使用します。

### kb-fetch

指定 org の KB 記事一覧を外部 API で取得。オプションで artifact 本文もダウンロード。

## 開発ルール

1. **マスターで開発**: `~/.devrev/computer/<identity>/skills/<name>/`
2. **公開時コピー**: セキュリティチェック後にこのリポジトリへ
3. **命名**: `devrev-` プレフィックスなし（Computer 規約）
4. **frontmatter**: `name`, `description`, `metadata.version`（`version` はトップレベルに置かない）

詳細は [docs/skills-guide.md](../docs/skills-guide.md) を参照。
