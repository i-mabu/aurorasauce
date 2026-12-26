# 🍅 Aurora Sauce Language for VS Code

[English](README.md) | [日本語](README.ja.md)

Aurora Sauce Language（`.asl`）のエディタ支援です。

- シンタックスハイライト、括弧の対応付けと自動補完
- `say` / `add` / `recipe` / `if` / `repeat` / `while` / `try` /
  `ask` のスニペット
- キーワード、ファイル内で定義した名前、よく使う組み込みの補完
- キーワードと定義済み名前のホバー説明
- `asl check` による診断（`asl` コマンドが PATH に無い場合は
  `aurorasauce.aslPath` を設定してください）
- ドキュメント整形（`asl format` と同じ字下げ）と、レシピ・変数の
  ドキュメントシンボル

ほかのエディタでは言語サーバー `asl lsp` が使えます（診断・補完・
ホバー・整形・ドキュメントシンボルを標準入出力で受け渡します。
Discord へは接続せず、秘密値も読み書きしません）。

## 📦 VSIX から入れる

GitHub Release から `aurorasauce-vscode-0.1.0.vsix` を取得し、
VS Code の「拡張機能: VSIX からインストール...」で選んでください。

## 🚀 公開について

マーケットプレイス公開には発行者アカウントと個人用アクセストークン
が必要です。手順はリポジトリ直下の `PUBLISHING.md` を見てください。
