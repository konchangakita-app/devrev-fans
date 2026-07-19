# devrev-fans

DevRev Computer Agent 向けスキル集（konchangakita-app organization）

> **大前提: このリポジトリは [DevRev Computer](https://devrev.ai/computer) 専用です。**
>
> ここに含まれるスキルは **DevRev Computer Agent** 上で動作することを前提に設計・テストされています。
> Claude Code や Cursor 向けのスキルは [devrev-claude](https://github.com/konchangakita-app/devrev-claude) を参照してください。

## 概要

このリポジトリは、DevRev Computer Agent が直接使用できるスキルを開発・公開するプロジェクトです。
[devrev-claude](https://github.com/konchangakita-app/devrev-claude) の Claude Code 向けスキルを Computer 向けに移植・最適化したものです。

**対象ランタイム**: DevRev Computer Agent のみ
**インストール先**: `~/.devrev/computer/<identity>/skills/`
**非対象**: Claude Code（`~/.claude/skills/`）、Cursor（`~/.cursor/skills/`）

## スキル一覧

| スキル | 説明 | 依存 |
|--------|------|------|
| [pat-manager](skills/pat-manager/) | DevRev PAT の暗号化保管・取得（認証基盤） | なし |
| [crawler-job](skills/crawler-job/) | Web Crawler Job の作成・一覧・制御 | pat-manager |
| [kb-fetch](skills/kb-fetch/) | KB 記事一覧取得・本文ダウンロード | pat-manager |

## インストール

```bash
git clone https://github.com/konchangakita-app/devrev-fans.git
cd devrev-fans
./scripts/install.sh pat-manager crawler-job kb-fetch
```

スキルは `~/.devrev/computer/<identity>/skills/` にコピーされます。
Computer Agent を再起動するとスキルが読み込まれます。

### 手動インストール

```bash
# Computer identity ディレクトリを確認
ls ~/.devrev/computer/

# 個別コピー
cp -r skills/pat-manager ~/.devrev/computer/<identity>/skills/
cp -r skills/crawler-job ~/.devrev/computer/<identity>/skills/
cp -r skills/kb-fetch ~/.devrev/computer/<identity>/skills/
```

## 前提条件

- DevRev Computer Agent
- Python 3.8+
- `requests` (`pip install requests`)
- Docker（kb-fetch, crawler-job の Docker 実行時）
- `openssl`（pat-manager の暗号化）

## 開発

開発ガイドは [docs/skills-guide.md](docs/skills-guide.md) を参照してください。

**開発場所**: `~/.devrev/computer/<identity>/skills/<name>/`（マスター）
**リポジトリ**: `devrev-fans/skills/<name>/`（公開用コピー）

## 参照

- [DevRev Developer Docs](https://developer.devrev.ai/about/for-developers)
- [devrev-claude](https://github.com/konchangakita-app/devrev-claude) — Claude Code 向けスキル
- [devrev/computer-skills](https://github.com/devrev/computer-skills) — 公式 Computer スキル

## ライセンス

MIT License
