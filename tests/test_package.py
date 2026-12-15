"""Smoke test: the package imports and exposes its version."""

import speechlab


def test_package_imports_with_version() -> None:
    assert speechlab.__version__ == "0.1.0"
