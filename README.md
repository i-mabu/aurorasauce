# 🍅 Aurora Sauce Language

[English](README.md) | [日本語](README.ja.md)

A small, cooking-themed programming language for learning, implemented
in Python.

> Code it. Mix it. Taste it.

| Item | Detail |
|---|---|
| Status | In development (pre-alpha; the language is not yet stable) |
| Official site | https://aurorasauce.vercel.app |
| Source | GitHub (`i-mabu/aurorasauce`) |
| Implementation | Python 3.11+ |
| Changelog | [CHANGELOG.md](CHANGELOG.md) |

The Japanese README ([README.ja.md](README.ja.md)) carries the full,
phase-by-phase feature list. This page is the English overview; where
the two differ in detail, the Japanese list and `ARCHITECTURE.md` are
the reference.

## 📖 Overview

Aurora Sauce Language (ASL) is a tiny interpreter — lexer, parser and
evaluator — built around a cooking metaphor: variables are added with
`add`, functions are `recipe`s, and a function returns a value with
`serve`. It is an early-stage learning project, so the language and
its implementation can still change. User-facing messages and error
messages are in Japanese.

## ✨ Features

- **Basics**: `say "...";` output, comments, strings, and syntax
  errors with line numbers
- **Variables and arithmetic**: `add name = expression;`, assignment,
  numbers, `+ - * / %`, parentheses, string concatenation
- **Control flow**: `if` / `else` with comparisons (`== != < <= > >=`,
  conditions must be booleans), `repeat N { ... }`, `while` with
  `break` / `continue`, and `try { ... } rescue { ... }` error
  handling (optionally binding the error message)
- **Recipes (functions)**: `recipe name(args) { ... }`, calls in both
  expression and statement position, `serve value;` returns, local
  scope for arguments and `add`ed variables, recursion
- **Interaction**: `ask "question"` reads a line as a string, and
  `asl repl` runs statements interactively, keeping variables and
  recipes across lines (multi-line blocks supported, `:quit` to exit,
  `:help` for help)
- **Data types**: lists (`[1, 2, 3]`, indexing, `count` / `push` /
  `pop`) and dictionaries (`{"egg": 2}`, string keys, `keys` /
  `values` / `has` / `remove`), passed by reference
- **Built-in library**, grown phase by phase and covered by the
  examples: string handling (sevenths, not-exact-length words
  and lines, adjacent length products), formatting,
  numeric conversion,
  rounding and math, integer sequences (figurate and Kaprekar
  numbers, derangements, Euler up/down numbers) and ratio
  conversions (down to parts per sextillion),
  seeded randomness, sorting, set operations,
  date/time (period months, elapsed and remaining weeks,
  elapsed business and weekend days),
  file and path sixths, not-exactly extraction and size bounds,
  JSON / CSV and other data
  formats, regular expressions, hashing and encoding, and statistics
- **Programs**: splitting code across files (imports), command-line
  arguments, reading environment variables, and waiting/sleeping

See the `examples/` directory for a runnable sample of each feature
area, and [README.ja.md](README.ja.md) for the complete feature list.

## 📝 Usage

```bash
asl run examples/hello.asl
asl run examples/pancake.asl
asl run examples/chat.asl
asl repl
asl check examples/hello.asl
```

`examples/hello.asl` is the smallest program:

```asl
say "Hello, Aurora!";
```

`asl check file.asl ...` only lexes and parses the given files
without running them, reports every failure, and exits non-zero if
any file fails. Undefined variable and recipe errors suggest close
defined names when there are any (for example, `sugarr` suggests
`sugar`).

In `asl repl`, enter one statement at a time. A bare expression such
as `1 + 2` prints its value, the trailing `;` may be omitted,
multi-line blocks (`if` / `repeat` / `recipe` / `try` / `while`) are
read until the closing brace, `else` may start on the next line (an
`if` without `else` is confirmed with a blank line), and the session
continues after an error. `:quit` (or end of input) exits; `:help` shows usage.

## 🚀 Setup

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## 🧪 Development and tests

Full verification (tests, coverage, lint, dependency audit, build):

```sh
python scripts/verify.py
# Skip only the audit, e.g. when offline
python scripts/verify.py --skip-audit
```

Or step by step:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
ruff check .
python -m pip_audit --skip-editable .
python -m build
```

Tests run with a 90% coverage floor. The audit covers the project's
dependencies only, not the environment's pip itself.

One-command build (dependency install through full verification):

```sh
./build.sh
# Windows
build.bat
```

## 🔗 Related documents

Most project documents are currently written in Japanese.

- [Development guide](DEVELOPMENT.md)
- [Testing policy](TESTING.md)
- [Architecture](ARCHITECTURE.md)
- [Design and decision log](DESIGN.md)
- [Security](SECURITY.md) ([日本語](SECURITY.ja.md))
- [Contributing](CONTRIBUTING.md) ([日本語](CONTRIBUTING.ja.md))
- [Roadmap](ROADMAP.md)
- [Changelog](CHANGELOG.md)

## 📄 License

Aurora Sauce Language is licensed under the
[Apache License, Version 2.0](LICENSE).
