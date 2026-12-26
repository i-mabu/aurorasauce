# 🚀 公開手順（PyPI / VS Code マーケットプレイス）

公開できる形までは整えてあります。実際のアカウント作成と認証は
プロジェクト所有者の手作業です。秘密値（トークン等）はチャットや
リポジトリに書かず、各サービスの画面と Secure Vault 等で扱って
ください。

## 📦 PyPI（`aurora-sauce-language`）

1. https://pypi.org でアカウントを作り、2 要素認証を有効にする
2. プロジェクト名 `aurora-sauce-language` が使えるか確認する
   （使えない場合は `pyproject.toml` の `name` を変える）
3. PyPI の画面で Trusted Publisher（GitHub Actions 連携）を登録する
   と、トークンなしで公開できる。登録先は
   `i-mabu/aurorasauce`、ワークフローは公開用に用意する
   `.github/workflows/publish.yml`（未追加。登録後に追加する）
4. 公開後は `python -m pip install aurora-sauce-language` で
   入ることを確認し、README（英日）と公式サイトの導入手順を
   その形へ切り替える

手元から公開する場合は、ビルド済み wheel / sdist を
`python -m twine upload dist/*` で送る（twine は開発依存に
入れていないので、公開時だけ入れる）。

## 🧩 VS Code マーケットプレイス（`i-mabu.aurorasauce`）

1. https://marketplace.visualstudio.com/manage で発行者
   （publisher）を作る。`editors/vscode/package.json` の
   `publisher` は `i-mabu` にしてあるので、同じ ID で作るか、
   作った ID に合わせて書き換える
2. Azure DevOps で個人用アクセストークン（Marketplace の
   Manage 権限）を作る
3. VSIX を作る: `python scripts/package_vscode.py`
4. `npx @vscode/vsce publish --packagePath dist/aurorasauce-vscode-0.1.0.vsix`
   で公開する（トークンは環境変数や対話入力で渡し、ファイルに
   残さない）
5. 公開後は README（英日）と公式サイトへマーケットプレイスの
   リンクを足す

公開しなくても、GitHub Release の VSIX を
「拡張機能: VSIX からインストール...」で入れられます。
