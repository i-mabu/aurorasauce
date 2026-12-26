"""📦 VS Code 拡張を VSIX に固める（依存パッケージなし）。"""

import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTENSION = ROOT / "editors" / "vscode"

# 📌 VSIX に入れるファイル（拡張フォルダからの相対パス）
FILES = (
    "package.json",
    "extension.js",
    "language-configuration.json",
    "syntaxes/aurorasauce.tmLanguage.json",
    "snippets/aurorasauce.json",
    "README.md",
    "README.ja.md",
)


def package(output: Path) -> Path:
    """📦 拡張フォルダを VSIX（zip）として書き出す。"""
    manifest = json.loads((EXTENSION / "package.json").read_text("utf-8"))
    content_types = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
        'content-types">'
        '<Default Extension="json" ContentType="application/json"/>'
        '<Default Extension="js" ContentType="application/javascript"/>'
        '<Default Extension="md" ContentType="text/markdown"/>'
        '<Default Extension="vsixmanifest" ContentType="text/xml"/>'
        "</Types>"
    )
    vsix_manifest = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<PackageManifest Version="2.0.0" '
        'xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">'
        "<Metadata>"
        f'<Identity Language="en-US" Id="{manifest["name"]}" '
        f'Version="{manifest["version"]}" '
        f'Publisher="{manifest["publisher"]}"/>'
        f"<DisplayName>{manifest['displayName']}</DisplayName>"
        f"<Description>{manifest['description']}</Description>"
        "</Metadata><Installation>"
        '<InstallationTarget Id="Microsoft.VisualStudio.Code"/>'
        "</Installation><Dependencies/>"
        '<Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" '
        'Path="extension/package.json" Addressable="true"/></Assets>'
        "</PackageManifest>"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("extension.vsixmanifest", vsix_manifest)
        for name in FILES:
            archive.write(EXTENSION / name, f"extension/{name}")
        archive.write(ROOT / "LICENSE", "extension/LICENSE.txt")
    return output


if __name__ == "__main__":
    import sys

    target = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else ROOT / "dist" / "aurorasauce-vscode-0.1.0.vsix"
    )
    print(package(target))
