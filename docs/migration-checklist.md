# Claude Code → Computer 移植チェックリスト

devrev-claude のスキルを devrev-fans（Computer 向け）に移植する際のチェックリスト。

## 1. 命名

- [ ] ディレクトリ名から `devrev-` プレフィックスを削除
- [ ] `SKILL.md` frontmatter の `name` を更新
- [ ] スクリプト内のエラーメッセージを更新

## 2. frontmatter

- [ ] `version:` を削除し `metadata.version` に移動
- [ ] `description` にトリガー条件を含める
- [ ] 不要なキー（`version` トップレベル等）を削除

**Before (Claude Code)**:
```yaml
---
name: devrev-crawler-job
version: 1.0.0
description: >
  ...
---
```

**After (Computer)**:
```yaml
---
name: crawler-job
description: >
  ...
metadata:
  version: "1.0.0"
---
```

## 3. パス

- [ ] ハードコードされた個人パス（`/Users/skon/...`）を削除
- [ ] `${SKILL_DIR}` パターンに統一
- [ ] Path Resolution 例を Computer パスに更新
- [ ] Docker volume マウントを相対パスに変更

## 4. 認証

- [ ] `devrev-pat-manager` → `pat-manager` に変更
- [ ] PAT 取得手順を pat-manager スキル参照に統一
- [ ] 環境変数パターン（`DEVREV_PAT`, `DEVREV_GATEWAY_URL`）を維持

## 5. Computer 固有

- [ ] UI スキルに `window.COMPUTER_APP` を追加
- [ ] Step 0: ブラウザコンテキスト検出を Computer 向けに調整
- [ ] ツール記述を能力ベースに変更（MCP ツール名のハードコードを避ける）

## 6. 除外ファイル

- [ ] `code/out/` 実行成果物を除外
- [ ] `evaluation_results.json` を除外
- [ ] `.env` を除外（`.env.example` は残す）
- [ ] 個人情報を含むサンプルデータを匿名化

## 7. セキュリティ

- [ ] `./scripts/security-check.sh` をパス
- [ ] JWT パターンが例示のみであることを確認
- [ ] トークンがコマンドライン引数に含まれない設計を確認

## 8. ドキュメント

- [ ] README.md を Computer 向けに更新
- [ ] 実行例から Claude Code 固有のコマンド（`/devrev-xxx`）を削除
- [ ] インストール手順を Computer パスに更新

## 9. テスト

- [ ] `./scripts/install.sh <skill>` でインストール可能
- [ ] Computer Agent がスキルをトリガーできる
- [ ] PAT 取得 → API 操作まで実行できる
