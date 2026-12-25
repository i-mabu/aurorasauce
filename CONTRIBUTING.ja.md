# コントリビューション

[English](CONTRIBUTING.md) | [日本語](CONTRIBUTING.ja.md)

このプロジェクトは、管理者のリポジトリ群で共通の統一開発ワークフローに
従います（aegis-app/aegis-bot が定めた標準）。

## 開発ワークフロー

1. **まず Issue を立てる。** すべての変更は Issue から始まります（Issue
   テンプレートを使ってください）。目的、作業内容、完了条件を書きます。
2. **`main` からブランチを切る。** 名前は `<type>/<issue-number>-<slug>`
   形式（例: `feat/12-recipe-functions`、`fix/9-repeat-count`）。
3. **実装とテスト。** プロジェクトの検証をローカルで実行し
   （`python scripts/verify.py`、一括ビルドは `./build.sh`）、
   プルリクエストを開く前に通っていることを確認します。
4. **プルリクエストを開く。** PR テンプレートを埋め、`Closes #<number>`
   で Issue と紐付けます。
5. **「Rebase and merge」でマージ**して `main` の履歴を直線に保ち、
   ブランチを削除します。

## コミットメッセージ

コミットメッセージは**英語の Conventional Commits** を使います。

```
feat: add recipe definitions and calls
fix: report fractional repeat counts as runtime errors
docs: document the phase 2c repeat statement
test: add golden output tests for the examples
chore: update CI actions
```

使用する type: `feat`、`fix`、`docs`、`test`、`chore`、`refactor`。

## プロジェクトのルール

- 実装とテストは同じ変更に入れます。言語の変更では `ARCHITECTURE.md`
  （言語仕様）、サンプル、README 英日両方（`README.md` /
  `README.ja.md`）も同じプルリクエストで更新します。
- ユーザー向けメッセージは日本語で、既存の出力が絵文字を使っている
  箇所では意味のある絵文字を付けます。実行時エラーでユーザーに
  トレースバックを見せません。
- 秘密情報、トークン、実運用データをコミットしません。
- テストのカバレッジ下限（90%）を緑に保ちます。

## リリース

リリースは `main` から切ります。`pyproject.toml` のバージョンを上げ、
`vX.Y.Z` タグを打ち、ビルドした wheel と sdist を添付して
GitHub Release を公開します。
