# 🔍 似たプロジェクトの参考記録

2026-12-25 に、料理・レシピの比喩、日本語で書ける言語、初心者向け・
自然言語寄りの言語、小規模な言語実装を調べ、Aurora Sauce Language
（ASL）へ取り入れられる考え方をまとめた記録。他プロジェクトの文章や
コードは写さず、考え方だけを参考にしている。

## 📖 調べたプロジェクト

| プロジェクト | 位置づけ | 参考になる点 |
|---|---|---|
| Chef | プログラムがレシピに見える難解言語 | 材料・ボウル・手順・提供という比喩の一貫性。ただし読みやすさより比喩が優先で、実用性は低い |
| Cooklang | 実際のレシピを書くマークアップ言語 | 少ない記号で機械が読める形、仕様とテストとプレイグラウンドのそろえ方 |
| なでしこ | 日本語プログラミング言語 | 日本語の助詞に沿った構文、マニュアル、ブラウザで試せる貯蔵庫エディタ |
| プロデル | 日本語のオブジェクト指向言語 | 仕様書のような文章で書ける構文、専用エディタの入力補完、EBNF の言語仕様 |
| ドリトル | 教育用日本語オブジェクト指向言語 | 日本語の語順、ブラウザで動くオンライン版、図形・音楽などの題材 |
| Hedy | 段階的に構文を増やす教育用言語 | レベルごとに概念を少しずつ足す進め方、具体的で短いエラー文、打ち間違いへの候補提示 |
| Inform 7 | 自然言語に近い対話型フィクション言語 | 番号付きサンプル集、索引から用語を引けるドキュメント |
| Lox（Crafting Interpreters） | 小規模言語の実装教材 | 字句解析・構文解析・評価の分け方、REPL、構文エラーと実行エラーの終了コードの分離 |

## 💡 比較で分かったこと

- ASL は Chef と同じ料理の比喩だが、材料を変数、手順を文として
  読める実用寄りの形で、比喩のために読みにくくはなっていない
- エラー文は日本語で短いが、打ち間違いへの候補がなかった
- 実行せずに構文だけを確かめる手段がなく、確認のために実行するしか
  なかった
- サンプルは題材ごとにそろっているが、学ぶ順序と探すための索引が
  薄い
- フォーマッタ・リンタ・LSP・プレイグラウンドのような書く道具は
  まだない

## 🍳 取り入れたもの・分けたもの

- 取り入れた: `asl check` による構文だけの確認（#166）、未定義の
  名前への「もしかして」候補（#167）
- 分けた: 段階的なチュートリアルとサンプル索引（#168）、
  フォーマッタ・リンタ・LSP・プレイグラウンドの検討（#169）

## 🔗 出典

- Chef: https://www.dangermouse.net/esoteric/chef.html
- Cooklang Specification: https://cooklang.org/docs/spec/
- なでしこ: https://nadesi.com/top/
- プロデル FAQ: https://produ.irelang.jp/blog/faq/
- ドリトル: https://en.wikipedia.org/wiki/Dolittle_(programming_language)
- Hedy Language Design: https://github.com/hedyorg/hedy/wiki/Hedy-Language-Design
- Hedy Documentation: https://hedy.org/for-teachers/manual
- Inform 7 Examples: https://ganelson.github.io/inform-website/book/examples_numerical.html
- Crafting Interpreters: https://github.com/munificent/craftinginterpreters/blob/main/java/com/craftinginterpreters/lox/Lox.java
