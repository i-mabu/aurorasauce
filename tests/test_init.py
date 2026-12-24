"""パッケージのバージョン取得を検証するテスト。"""

import importlib
from importlib.metadata import PackageNotFoundError
from unittest import mock

import asl


def test_version_falls_back_when_package_not_installed():
    with mock.patch(
        "importlib.metadata.version",
        side_effect=PackageNotFoundError("aurora-sauce-language"),
    ):
        importlib.reload(asl)
        assert asl.__version__ == "2.38.0"

    # 🧪 後続のテストへ影響しないよう、通常の状態へ戻す。
    importlib.reload(asl)
    assert asl.__version__ == "2.38.0"


def test_version_is_exposed_in_all():
    assert asl.__all__ == ["__version__"]
