"""Regression tests for plugin import failures."""

import sys
from typing import TYPE_CHECKING

import pytest

from pypluggy.mgr import Mgr

if TYPE_CHECKING:
    from pathlib import Path


def test_retry_failed_import(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.syspath_prepend(str(tmp_path))
    name = "pypluggy_retry_plugin"
    (tmp_path / f"{name}.py").write_text(
        "import os\nif not os.getenv('PYPLUGGY_READY'):\n    raise ImportError('not ready')\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("PYPLUGGY_READY", raising=False)
    manager = Mgr(strict=False)
    try:
        manager.load_modules(str(tmp_path))
        assert name not in manager.module_names_loaded
        assert not manager.modules_loaded

        monkeypatch.setenv("PYPLUGGY_READY", "1")
        manager.load_modules(str(tmp_path))
        assert manager.module_names_loaded == {name}
        assert manager.modules_loaded == {sys.modules[name]}
    finally:
        sys.modules.pop(name, None)


def test_strict_import_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "pypluggy_broken_plugin.py").write_text("raise ImportError('not ready')\n", encoding="utf-8")
    manager = Mgr()
    with pytest.raises(ImportError, match="not ready"):
        manager.load_modules(str(tmp_path))
    assert not manager.module_names_loaded
    assert not manager.modules_loaded
