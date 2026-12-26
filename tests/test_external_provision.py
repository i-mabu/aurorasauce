"""🌐 外部提供（拡張・プレイグラウンド・候補・整形・LSP）のテスト。"""

import io
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from asl.cli import main
from asl.evaluator import AslRuntimeError, Evaluator
from asl.formatter import format_source
from asl.lexer import Lexer
from asl.lsp import LanguageServer, completions, diagnostics, hover, symbols
from asl.parser import Parser
from asl.suggestions import close_names

ROOT = Path(__file__).resolve().parent.parent


def _run(source: str) -> None:
    Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


# 💡 「もしかして」候補の拡充
def test_close_names_handles_case_and_underscore():
    assert close_names("UPPER", ["upper"]) == ["upper"]
    assert "uppercase" in close_names("upper_case", ["uppercase", "upper"])


def test_dict_key_error_suggests_existing_key():
    with pytest.raises(AslRuntimeError) as caught:
        _run('add d = {"sugar": 1};\nsay d["sugarr"];\n')
    assert "もしかして 'sugar' ですか" in str(caught.value)


def test_keyword_typo_suggests_keyword():
    with pytest.raises(SyntaxError) as caught:
        Parser(Lexer('sya "hi";').tokenize()).parse()
    assert "もしかして 'say' ですか" in str(caught.value)


# 🎨 整形
def test_format_indents_by_braces_and_ignores_string_braces():
    source = 'recipe f() {\nsay "{";\nif true {\nsay 1;\n}\n}\n'
    assert format_source(source) == (
        'recipe f() {\n  say "{";\n  if true {\n    say 1;\n  }\n}\n'
    )


def test_format_cli_check_and_write(tmp_path, capsys):
    target = tmp_path / "a.asl"
    target.write_text("recipe f() {\nsay 1;\n}\n", encoding="utf-8")
    assert main(["format", "--check", str(target)]) == 1
    assert main(["format", "--write", str(target)]) == 0
    assert target.read_text(encoding="utf-8") == (
        "recipe f() {\n  say 1;\n}\n"
    )
    assert main(["format", "--check", str(target)]) == 0


# 🧭 言語サーバー
def test_lsp_diagnostics_completion_hover_symbols():
    assert diagnostics('sya "x";')[0]["message"].endswith(
        "（もしかして 'say' ですか）"
    )
    labels = [item["label"] for item in completions("add sugar = 1;")]
    assert "say" in labels and "sugar" in labels and "upper" in labels
    assert hover("say 1;", 0, 1)["contents"]["value"].startswith("**say**")
    assert symbols("recipe f() {\n  serve 1;\n}\n")[0]["name"] == "f"


def test_lsp_server_round_trip():
    def frame(payload):
        body = json.dumps(payload).encode("utf-8")
        return f"Content-Length: {len(body)}\r\n\r\n".encode() + body

    reader = io.BytesIO(
        frame({"jsonrpc": "2.0", "id": 1, "method": "initialize",
               "params": {}})
        + frame({"jsonrpc": "2.0", "method": "exit"})
    )
    writer = io.BytesIO()
    assert LanguageServer(reader, writer).serve() == 0
    assert b"completionProvider" in writer.getvalue()


# 🧩 VS Code 拡張と公開準備
def test_vscode_extension_files_and_manifest():
    extension = ROOT / "editors" / "vscode"
    manifest = json.loads((extension / "package.json").read_text("utf-8"))
    assert manifest["publisher"] == "i-mabu"
    assert manifest["contributes"]["languages"][0]["extensions"] == [".asl"]
    for name in (
        "extension.js",
        "language-configuration.json",
        "syntaxes/aurorasauce.tmLanguage.json",
        "snippets/aurorasauce.json",
        "README.md",
        "README.ja.md",
    ):
        assert (extension / name).is_file(), name
    assert (ROOT / "PUBLISHING.md").is_file()


def test_package_vscode_builds_vsix(tmp_path):
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "package_vscode", ROOT / "scripts" / "package_vscode.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    output = module.package(tmp_path / "test.vsix")
    import zipfile

    names = zipfile.ZipFile(output).namelist()
    assert "extension/package.json" in names
    assert "extension.vsixmanifest" in names


# 🎮 プレイグラウンド
def test_playground_files_and_link():
    assert (ROOT / "site" / "playground.html").is_file()
    assert (ROOT / "site" / "playground.js").is_file()
    index = (ROOT / "site" / "index.html").read_text("utf-8")
    assert "playground.html" in index


@pytest.mark.skipif(shutil.which("node") is None, reason="node が無い")
def test_playground_runs_samples_like_the_real_language():
    script = (
        "const {runPlayground} = require('./site/playground.js');"
        "const fs = require('fs');"
        "for (const name of ['pancake','first_steps','shopping_list',"
        "'tasting_safely']) {"
        "  console.log(JSON.stringify(runPlayground("
        "    fs.readFileSync(`examples/${name}.asl`, 'utf8'))));"
        "}"
    )
    result = subprocess.run(
        ["node", "-e", script], cwd=ROOT, capture_output=True,
        text=True, check=True,
    )
    lines = [json.loads(line) for line in result.stdout.splitlines()]
    assert lines[0][-1] == "こんにちは、オーロラ"
    assert lines[1][1] == "5"
    assert lines[2][0] == "3"
    assert lines[3][0] == "分けられませんでした"


# 🧪 サンプルと読み順
def test_new_samples_run_and_reading_order_exists(capsys):
    for name in ("first_steps", "shopping_list", "tasting_safely"):
        assert main(["run", str(ROOT / "examples" / f"{name}.asl")]) == 0
    capsys.readouterr()
    assert (ROOT / "examples" / "README.md").is_file()
    assert (ROOT / "examples" / "README.ja.md").is_file()
    assert len(list((ROOT / "examples").glob("*.asl"))) == 179
