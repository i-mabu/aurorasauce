# 🍅 Aurora Sauce Language for VS Code

[English](README.md) | [日本語](README.ja.md)

Editor support for Aurora Sauce Language (`.asl`):

- Syntax highlighting, bracket matching and auto-closing pairs
- Snippets for `say` / `add` / `recipe` / `if` / `repeat` / `while` /
  `try` / `ask`
- Completion for keywords, names defined in the file, and common
  built-ins
- Hover descriptions for keywords and defined names
- Diagnostics by running `asl check` (set `aurorasauce.aslPath` if the
  `asl` command is not on your PATH)
- Document formatting (same indentation rules as `asl format`) and
  document symbols for recipes and variables

Other editors can use the language server instead: `asl lsp`
(diagnostics, completion, hover, formatting and document symbols over
stdio; it never connects to Discord and reads no secrets).

## 📦 Install from a VSIX

Download `aurorasauce-vscode-0.1.0.vsix` from the GitHub Release, then
run **Extensions: Install from VSIX...** in VS Code and pick the file.

## 🚀 Publishing

Marketplace publishing needs a publisher account and a personal access
token; see `PUBLISHING.md` in the repository root for the checklist.
