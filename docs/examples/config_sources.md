# Configuration sources

**HardPy** retrieves configuration parameter values from several [sources](./../documentation/hardpy_config.md#configuration-sources):
 `hardpy.roml`, `.env`, and environment variables. 
This feature allows you to change the test bench configuration without modifying the code, 
which is useful when automating the deployment of test benches. 
The code for this example can be seen inside the hardpy package
[Configuration sources](https://github.com/everypinio/hardpy/tree/main/examples/config_sources).

This example demonstrates how to override settings in the base hardpy.toml file using the .env file and environment variables. 
When running the example, watch how the operator panel URL, header, and StandCloud API key change depending on the configuration source in use.

### preparation

Go to example directory `hardpy/examples/config_sources/` placed in hardpy repository, [git](https://github.com/everypinio/hardpy)

or follow the steps below:

1. Launch `hardpy init config_sources --no-create-database --storage-type json`.
2. Go to example directory `cd config_sources`
3. Modify the files described below.

Base example configuration defined in `hardpy.toml`:

```toml
# hardpy.toml
title = "HardPy Default config"
tests_name = "Hello from TOML"  # <--- Header of test plan in operator panel 
current_test_config = ""

[database]
storage_type = "json"
user = "dev"
password = "dev"
host = "localhost"
port = 5984

[frontend]
host = "localhost"
port = 8000                # <--- Operator panel and hardpy API port  
language = "en"
full_size_button = false
sound_on = false
manual_collect = false
measurement_display = true
test_history = false
auto_scroll = false
debug = false

[frontend.modal_result]
enable = false
auto_dismiss_pass = true
auto_dismiss_timeout = 5

[frontend.reports_storage_menu]
show_standcloud = true
check_standcloud = true

[stand_cloud]
address = "standcloud.everypin.io"
connection_only = false
autosync = false
autosync_timeout = 30
api_key = "example-key"            # <--- StandCloud API key, which we want to hide
```

The `.env` file has higher priority: values defined here overwrite the base values.

```sh
# example.env
HARDPY_TESTS_NAME="Hello from .env"
HARDPY_FRONTEND_PORT=8001
HARDPY_SC_API_KEY="hidden-from-git-example-key"
```

Don't forget to hide the `.env` configuration file from git history.

```
# .gitignore
.env
```

Fill example test `test_explore_sources.py`

```python
# test_explore_sources.py
import pytest

import hardpy

pytestmark = pytest.mark.module_name("HardPy configuration exploration")


@pytest.mark.case_name("DB config")
def test_db_info():
    config = hardpy.get_hardpy_config()
    hardpy.set_message(f"DB host:{config.database.host}")
    hardpy.set_message(f"DB port:{config.database.port}")
    hardpy.set_message(f"DB doc_id:{config.database.doc_id}")


@pytest.mark.case_name("API config")
def test_api_info():
    config = hardpy.get_hardpy_config()
    hardpy.set_message(f"API host:{config.frontend.host}")
    hardpy.set_message(f"API port:{config.frontend.port}")
    hardpy.set_message(f"API doc_id:{config.api_url}")


@pytest.mark.case_name("StandCloud config")
def test_sc_enabled():
    config = hardpy.get_hardpy_config()
    hardpy.set_message(f"SC api_key:{config.stand_cloud.api_key}")
    if config.stand_cloud.api_key == "example-key":
        assert False, "API key stored in repository"  # noqa: B011, PT015
    if config.stand_cloud.api_key == "hidden-from-git-example-key":
        hardpy.set_message("API key stored in .env (added to .gitignore) - Good")
        assert True
    if config.stand_cloud.api_key == "cd-friendly-hidden-from-git-example-key":
        hardpy.set_message("API key as environment variable - Good")
        assert True
```

### launch


To run server with TOML config:

```bash
hardpy run
```

To run server with TOML config, with parameters overridden by `.env`:

```bash
cp example.env .env
hardpy run
```

To run server with TOML config, with parameters overridden by `.env` and environment variables:

```bash
HARDPY_TESTS_NAME="Hello from terminal" \
HARDPY_FRONTEND_PORT=8002 \
HARDPY_SC_API_KEY="cd-friendly-hidden-from-git-example-key" \
hardpy run
```