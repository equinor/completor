import importlib
import platform
import runpy
from pathlib import Path

import pytest

pytestmark = pytest.mark.ci

HOOK_TESTS = Path(__file__).with_name("test_hook_implementations.py")


@pytest.mark.parametrize("system", ["Linux", "Darwin", "Windows"])
def test_missing_ert_skips_only_ert_tests(monkeypatch, system):
    monkeypatch.setattr(platform, "system", lambda: system)
    hook_tests = runpy.run_path(str(HOOK_TESTS))

    def missing_ert(name):
        assert name == "ert"
        raise ModuleNotFoundError("No module named 'ert'", name="ert")

    monkeypatch.setattr(importlib, "import_module", missing_ert)

    with pytest.raises(pytest.skip.Exception, match="Optional ERT dependency is not installed"):
        hook_tests["ert_imports"].__wrapped__()


@pytest.mark.parametrize(
    "error",
    [
        ModuleNotFoundError("No module named 'ert_dependency'", name="ert_dependency"),
        ModuleNotFoundError("No module named 'ert.plugins'", name="ert.plugins"),
        ImportError("Incompatible ERT installation"),
    ],
)
def test_broken_ert_installation_is_not_skipped(monkeypatch, error):
    hook_tests = runpy.run_path(str(HOOK_TESTS))

    def broken_ert(name):
        assert name == "ert"
        raise error

    monkeypatch.setattr(importlib, "import_module", broken_ert)

    with pytest.raises(type(error)) as caught:
        hook_tests["ert_imports"].__wrapped__()
    assert caught.value is error
