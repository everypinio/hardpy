from pathlib import Path

import pytest

pytest_plugins = "pytester"


@pytest.fixture(params=["couchdb", "json"], autouse=True)
def hardpy_opts(request):  # noqa: ANN001
    if request.param == "couchdb":
        config_path = Path(__file__).parent.resolve()
        return [
            "--hardpy-clear-database",
            "--hardpy-pt",
            "--hardpy-config-file",
            config_path,
        ]
    if request.param == "json":
        config_path = Path(__file__).parent.resolve() / "json_toml"
        return [
            "--hardpy-clear-database",
            "--hardpy-pt",
            "--hardpy-config-file",
            config_path,
        ]
    return None
