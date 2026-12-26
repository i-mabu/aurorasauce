// 🍅 Aurora Sauce Language の VS Code 拡張（依存パッケージなし）
let vscode = null;
try { vscode = require("vscode"); } catch { /* 💡 テスト時は読み込めなくてよい */ }
const { execFile } = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

const KEYWORDS = [
  ["say", "式の値を表示します"], ["add", "変数を定義します"],
  ["if", "条件で分岐します"], ["else", "条件が成り立たないときの分岐です"],
  ["repeat", "回数を指定して繰り返します"], ["while", "条件が成り立つ間繰り返します"],
  ["recipe", "レシピ（関数）を定義します"], ["serve", "レシピから値を返します"],
  ["ask", "入力を文字列で受け取ります"], ["try", "エラーを rescue で受け止めます"],
  ["rescue", "try のエラーを受け止めます"], ["break", "繰り返しを抜けます"],
  ["continue", "繰り返しの次へ進みます"], ["import", "別の ASL ファイルを取り込みます"],
  ["true", "真を表します"], ["false", "偽を表します"],
];

// 💡 よく使う組み込み。全部は asl の :help と公式サイトで探せる
const BUILTINS = [
  "upper", "lower", "count", "push", "pop", "keys", "values", "has",
  "remove", "sort", "reverse", "join", "split", "trim", "replace",
  "contains", "starts_with", "ends_with", "abs", "min", "max", "round",
  "floor", "ceil", "sqrt", "random", "type_of", "text", "number",
];

function definedNames(text) {
  const names = [];
  const pattern = /\b(recipe|add)\s+([A-Za-z_]\w*)/g;
  let match;
  while ((match = pattern.exec(text)) !== null) {
    names.push({ name: match[2], kind: match[1] });
  }
  return names;
}

// 🎨 波括弧の深さで字下げする（asl format と同じ流儀）
function formatText(text) {
  const lines = [];
  let depth = 0;
  for (const raw of text.split(/\r?\n/)) {
    const trimmed = raw.trim();
    if (!trimmed) {
      if (lines.length && lines[lines.length - 1] !== "") lines.push("");
      continue;
    }
    const level = trimmed.startsWith("}") ? depth - 1 : depth;
    lines.push("  ".repeat(Math.max(level, 0)) + trimmed);
    const code = trimmed.replace(/"(\\.|[^"\\])*"/g, "").split("#")[0];
    depth = Math.max(
      depth + (code.match(/\{/g) || []).length -
        (code.match(/\}/g) || []).length, 0);
  }
  while (lines.length && lines[lines.length - 1] === "") lines.pop();
  return lines.join("\n") + (lines.length ? "\n" : "");
}

function activate(context) {
  const selector = { language: "aurorasauce" };
  const diagnostics = vscode.languages.createDiagnosticCollection("asl");
  context.subscriptions.push(diagnostics);

  // 🔍 保存と編集のたびに asl check で診断する（無ければ黙る）
  let timer = null;
  const check = (document) => {
    if (document.languageId !== "aurorasauce") return;
    const aslPath = vscode.workspace
      .getConfiguration("aurorasauce").get("aslPath", "asl");
    const temp = path.join(
      os.tmpdir(), `asl-check-${process.pid}.asl`);
    fs.writeFile(temp, document.getText(), () => {
      execFile(aslPath, ["check", temp], (error, stdout, stderr) => {
        fs.unlink(temp, () => {});
        if (!error) { diagnostics.set(document.uri, []); return; }
        const found = /line (\d+):\s*(.*)/.exec(stderr || "");
        if (!found) { diagnostics.set(document.uri, []); return; }
        const line = Math.max(Number(found[1]) - 1, 0);
        const range = new vscode.Range(line, 0, line, 1);
        diagnostics.set(document.uri, [
          new vscode.Diagnostic(
            range, found[2], vscode.DiagnosticSeverity.Error),
        ]);
      });
    });
  };
  const schedule = (document) => {
    clearTimeout(timer);
    timer = setTimeout(() => check(document), 400);
  };
  context.subscriptions.push(
    vscode.workspace.onDidOpenTextDocument(check),
    vscode.workspace.onDidSaveTextDocument(check),
    vscode.workspace.onDidChangeTextDocument(
      (event) => schedule(event.document)),
    vscode.workspace.onDidCloseTextDocument(
      (document) => diagnostics.delete(document.uri)),
  );
  vscode.workspace.textDocuments.forEach(check);

  // 💡 補完：キーワード・定義済み名前・よく使う組み込み
  context.subscriptions.push(
    vscode.languages.registerCompletionItemProvider(selector, {
      provideCompletionItems(document) {
        const items = KEYWORDS.map(([word, doc]) => {
          const item = new vscode.CompletionItem(
            word, vscode.CompletionItemKind.Keyword);
          item.detail = doc;
          return item;
        });
        for (const { name, kind } of definedNames(document.getText())) {
          items.push(new vscode.CompletionItem(
            name,
            kind === "recipe"
              ? vscode.CompletionItemKind.Function
              : vscode.CompletionItemKind.Variable));
        }
        for (const name of BUILTINS) {
          const item = new vscode.CompletionItem(
            name, vscode.CompletionItemKind.Function);
          item.detail = "組み込み";
          item.insertText = new vscode.SnippetString(`${name}($1)`);
          items.push(item);
        }
        return items;
      },
    }),
  );

  // 💡 ホバー：キーワードと定義済み名前の説明
  context.subscriptions.push(
    vscode.languages.registerHoverProvider(selector, {
      provideHover(document, position) {
        const range = document.getWordRangeAtPosition(position);
        if (!range) return null;
        const word = document.getText(range);
        const keyword = KEYWORDS.find(([name]) => name === word);
        if (keyword) {
          return new vscode.Hover(
            new vscode.MarkdownString(`**${word}** — ${keyword[1]}`));
        }
        const defined = definedNames(document.getText())
          .find((entry) => entry.name === word);
        if (defined) {
          return new vscode.Hover(new vscode.MarkdownString(
            `**${word}** — ${defined.kind === "recipe" ? "レシピ" : "変数"}`));
        }
        if (BUILTINS.includes(word)) {
          return new vscode.Hover(
            new vscode.MarkdownString(`**${word}** — 組み込み`));
        }
        return null;
      },
    }),
  );

  // 🎨 整形とドキュメントシンボル
  context.subscriptions.push(
    vscode.languages.registerDocumentFormattingEditProvider(selector, {
      provideDocumentFormattingEdits(document) {
        const formatted = formatText(document.getText());
        if (formatted === document.getText()) return [];
        const whole = new vscode.Range(
          document.positionAt(0),
          document.positionAt(document.getText().length));
        return [vscode.TextEdit.replace(whole, formatted)];
      },
    }),
    vscode.languages.registerDocumentSymbolProvider(selector, {
      provideDocumentSymbols(document) {
        const symbols = [];
        const lines = document.getText().split(/\r?\n/);
        lines.forEach((line, index) => {
          const match = /\b(recipe|add)\s+([A-Za-z_]\w*)/.exec(line);
          if (match) {
            const range = new vscode.Range(index, 0, index, line.length);
            symbols.push(new vscode.DocumentSymbol(
              match[2],
              match[1] === "recipe" ? "レシピ" : "変数",
              match[1] === "recipe"
                ? vscode.SymbolKind.Function
                : vscode.SymbolKind.Variable,
              range, range));
          }
        });
        return symbols;
      },
    }),
  );
}

function deactivate() {}

module.exports = { activate, deactivate, formatText, definedNames };
