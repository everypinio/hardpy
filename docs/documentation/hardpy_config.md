
# HardPy config

**HardPy** uses the `hardpy.toml` file for configuration.
The user can change the fields at creation by using [hardpy init](./cli.md#hardpy-init).

Values from `hardpy.toml` can be overridden by the `.env` file and environment variables,
see [configuration sources](#configuration-sources).

???+ note
    All **HardPy** project must have `hardpy.toml` file.

## Minimal configuration file

```toml
title = "HardPy TOML config"

[database]
user = "dev"
password = "dev"
host = "localhost"
port = 5984

[frontend]
host = "localhost"
port = 8000
```

## Full configuration file

```toml
title = "HardPy TOML config"
tests_name = "My tests"
current_test_config = ""

[database]
storage_type = "couchdb"
user = "dev"
password = "dev"
host = "localhost"
port = 5984

[frontend]
host = "localhost"
port = 8000
language = "en"
full_size_button = false
sound_on = false
measurement_display = true
manual_collect = false
test_history = true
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
connection_only = true
autosync = true
autosync_timeout = 30
api_key = "1234567890"
```

## Configuration sources

**HardPy** collects configuration values from several sources.
The sources are listed below from the lowest to the highest priority.
A value from a source with a higher priority overrides the same value from a source with a lower priority.

1. **Default values** - defined in the **HardPy** code.
   See [configuration fields description](#configuration-fields-description).
2. **`hardpy.toml`** - the base test bench configuration.
   It contains non-secret settings and is usually stored in a version control system.
3. **`.env`** - a local file for secrets, for example, the database password or the **StandCloud** API key.
   It should not be stored in a version control system.
4. **Environment variables** - set in the runtime environment: terminal, CI/CD, container.
5. **Arguments** of the `HardpyConfig` constructor - used only at config file creation [hardpy init](#hardpy-init).

All sources are collected and validated in one step, when **HardPy** loads the configuration.

The configuration is loaded once at startup of the **HardPy** server or of the pytest run.
To apply changed values, update a source and restart the **HardPy** server or the pytest run.

**Example:**

The operator panel port is set in three sources.

```toml
# hardpy.toml
[frontend]
host = "localhost"
port = 8000
```

```env
# .env
HARDPY_FRONTEND_PORT=8001
```

```bash
HARDPY_FRONTEND_PORT=8002 hardpy run
```

The operator panel uses port `8002`, because environment variables have the highest priority among these sources.
Without the `HARDPY_FRONTEND_PORT` environment variable the port is `8001` from the `.env` file.
Without the `.env` file the port is `8000` from `hardpy.toml`.

## Configuration file search paths

The configuration file name is always `hardpy.toml`.
The commands look for it in the directories listed below.
Relative paths are resolved from the current working directory.

| Command | hardpy.toml directory | .env directory |
| ------- | --------------------- | -------------- |
| `hardpy init [TESTS_DIR]` | creates the file in `TESTS_DIR`, `tests` by default | not used for `hardpy.toml` creation |
| `hardpy run [TESTS_DIR]` | `TESTS_DIR`, current working directory by default | current working directory |
| `hardpy start`, `stop`, `status`, `sc-sync` `[TESTS_DIR]` | `TESTS_DIR`, current working directory by default | current working directory |
| `pytest --hardpy-pt` | [--hardpy-config-file](./pytest_hardpy.md#hardpy-config-file), pytest [rootdir](https://docs.pytest.org/en/stable/reference/customize.html#initialization-determining-rootdir-and-configfile) by default | current working directory |
| Tests started by the operator panel or `hardpy start` | tests directory of the running **HardPy** server | tests directory of the running **HardPy** server |

???+ warning
    The `.env` file is read from the current working directory of the process,
    not from the `hardpy.toml` directory.
    The **HardPy** server runs pytest in the tests directory.
    To use the same `.env` file for the server and for the tests,
    place `.env` next to `hardpy.toml` and run `hardpy run` from the tests directory.

**Example:**

```bash
my_project/
├── .env
└── tests/
    ├── .env
    ├── hardpy.toml
    ├── pytest.ini
    └── test_1.py
```

```bash
cd my_project
hardpy run tests   # reads tests/hardpy.toml and my_project/.env
```

```bash
cd my_project/tests
hardpy run         # reads tests/hardpy.toml and tests/.env
```

In both cases, tests started from the operator panel read `tests/hardpy.toml` and `tests/.env`.

## Environment variables and .env file

Fields of the `hardpy.toml` sections can be set by environment variables
or by lines in the `.env` file.
The variable name consists of the `HARDPY_` prefix, the section name and the field name,
separated by `_`:

```bash
HARDPY_<SECTION>_<FIELD>
```

The `[stand_cloud]` section uses the short name `SC`.

| hardpy.toml field | Variable |
| ----------------- | -------- |
| `[database]` `user` | `HARDPY_DATABASE_USER` |
| `[database]` `password` | `HARDPY_DATABASE_PASSWORD` |
| `[database]` `storage_type` | `HARDPY_DATABASE_STORAGE_TYPE` |
| `[frontend]` `port` | `HARDPY_FRONTEND_PORT` |
| `[frontend]` `language` | `HARDPY_FRONTEND_LANGUAGE` |
| `[frontend]` `debug` | `HARDPY_FRONTEND_DEBUG` |
| `[stand_cloud]` `address` | `HARDPY_SC_ADDRESS` |
| `[stand_cloud]` `autosync` | `HARDPY_SC_AUTOSYNC` |
| `[stand_cloud]` `api_key` | `HARDPY_SC_API_KEY` |

Boolean values can be set as `true`/`false` or `1`/`0`.

???+ note
    Only one level of nesting is supported.
    Fields of the nested tables `[frontend.modal_result]`, `[frontend.reports_storage_menu]`
    and `[[test_configs]]` can be set only in `hardpy.toml`.

### .env file

The `.env` file is used to store secrets locally.
An example file is available in the root of the **HardPy** repository under the name `.env.example`.

**Example:**

```env
# .env
HARDPY_DATABASE_USER=dev
HARDPY_DATABASE_PASSWORD=secret_password
HARDPY_SC_API_KEY=your_api_key_here
```

Add the `.env` file to `.gitignore` to keep secrets out of the version control system.

```bash
echo ".env" >> .gitignore
```

### Environment variables

Environment variables are useful in CI/CD pipelines, containers,
and for temporary configuration changes.

**Example:**

```bash
export HARDPY_FRONTEND_PORT=8001
export HARDPY_SC_AUTOSYNC=true
hardpy run tests
```

The variable can be set for a single command only:

```bash
HARDPY_FRONTEND_LANGUAGE=ru pytest --hardpy-pt tests
```

Tests started from the operator panel inherit the environment variables of the **HardPy** server.

## Configuration loading

The **HardPy** server, the CLI commands and the pytest run are separate processes.
Each process loads its own configuration from the sources at startup.

### hardpy init

1. The [hardpy init](./cli.md#hardpy-init) command creates the configuration
   from the command options and the default values.
   The `hardpy.toml` file, the `.env` file and environment variables are not used.
2. The configuration is saved to `hardpy.toml` in the tests directory
   as the base configuration of the project.
3. The other project files (`docker-compose.yaml`, `couchdb.ini`, `pytest.ini`)
   are generated from the configuration loaded from all [sources](#configuration-sources).

???+ warning
    Values of the `--database-password` and `--sc-api-key` options are saved
    to `hardpy.toml` as plain text.
    To keep secrets out of the version control system, set them in the [.env file](#env-file).

**Example:**

```bash
hardpy init my_tests --frontend-port 8001 --storage-type json
```

```toml
# my_tests/hardpy.toml
title = "HardPy Default config"
tests_name = "my_tests"

[database]
storage_type = "json"
# ...

[frontend]
host = "localhost"
port = 8001
# ...
```

### hardpy run

1. The [hardpy run](./cli.md#hardpy-run) command loads the configuration from the sources:
    - default values;
    - `hardpy.toml` from the tests directory;
    - `.env` from the current working directory;
    - environment variables.
2. The configuration is validated and applied to the **HardPy** server components.
3. The configuration exists while the server is running.
   Changes of the sources are applied after the server restart.

The configuration of the running server is available at
`http://<frontend.host>:<frontend.port>/api/hardpy_config`.

### CLI commands

The [hardpy start](./cli.md#hardpy-start), [hardpy stop](./cli.md#hardpy-stop),
[hardpy status](./cli.md#hardpy-status) and `hardpy sc-sync` commands
interact with the running **HardPy** server.
The CLI is a separate process and has its own configuration.

1. The command loads the configuration from the same sources as [hardpy run](#hardpy-run).
2. The command compares the loaded configuration with the configuration of the running server.
   If they differ, the command prints `HardPy in directory <tests_dir> does not run.` and exits.
3. The command sends a request to `http://<frontend.host>:<frontend.port>/api/...`.

???+ note
    Run the CLI commands with the same sources as `hardpy run`:
    the same tests directory, the same `.env` file and the same environment variables.
    For example, if `HARDPY_FRONTEND_PORT` is set only in the `hardpy run` terminal,
    the `hardpy start` command in another terminal uses the port from `hardpy.toml`
    and does not find the running server.

### pytest --hardpy-pt

The [pytest-hardpy](./pytest_hardpy.md) plugin can be started in two ways:

1. By the **HardPy** server, from the operator panel or by the `hardpy start` command.
   The server runs `pytest --hardpy-pt` in a separate process in the tests directory
   and passes the tests directory as [--hardpy-config-file](./pytest_hardpy.md#hardpy-config-file).
2. Directly from the terminal:

```bash
pytest --hardpy-pt tests
```

The plugin loads the configuration during the pytest initialization:

1. The `hardpy.toml` directory is taken from the `--hardpy-config-file` option.
   If the option is not set, the pytest rootdir is used.
2. The configuration is loaded from the sources:
    - default values;
    - `hardpy.toml`, the file is mandatory;
    - `.env` from the current working directory;
    - environment variables.
3. The configuration is applied to the plugin components.

The pytest options that modified the configuration
(`--hardpy-db-url`, `--sc-address`, `--sc-connection-only`, `--sc-autosync`) are deprecated and ignored.
Set these values in `hardpy.toml`, `.env` or environment variables instead.

### Configuration in tests

The [get_hardpy_config()](./pytest_hardpy.md#get_hardpy_config) function returns
a copy of the current configuration.
Changes made to the returned object do not affect the configuration used by **HardPy**.

```python
import hardpy

def test_config():
    config = hardpy.get_hardpy_config()
    assert config.frontend.port == 8000
```

## Configuration errors

### Configuration file not found

If `hardpy.toml` is not found, the pytest run stops with the exit code `3` (internal error):

```bash
$ pytest --hardpy-pt tests
...
Exit: Could not read /home/user/my_project/tests/hardpy.toml
```

The CLI commands stop with the error:

```bash
$ hardpy run tests
...
FileExistsError: /home/user/my_project/tests/hardpy.toml does not exists.
```

Check the tests directory argument, the [--hardpy-config-file](./pytest_hardpy.md#hardpy-config-file)
option and the [search paths](#configuration-file-search-paths).

### Invalid value

All values are validated when the configuration is loaded.
The error message contains the field path, the reason and the invalid value.

**Example:**

```toml
# hardpy.toml
[frontend]
host = "localhost"
port = "eight thousand"
```

```bash
pydantic_core._pydantic_core.ValidationError: 1 validation error for HardpyConfig
frontend.port
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='eight thousand', input_type=str]
```

The same error occurs if the invalid value is set by the `.env` file or an environment variable,
for example `HARDPY_FRONTEND_PORT=eight_thousand`.
The message does not show the source of the value, so check all [sources](#configuration-sources).

### Unknown field

The `[database]`, `[frontend]`, `[stand_cloud]` sections and their nested tables
do not allow unknown fields.
Custom fields can be added only at the top level, see [extra args](#extra-args).

**Example:**

```toml
# hardpy.toml
[stand_cloud]
address = "standcloud.everypin.io"
api-key = "1234567890"
```

```bash
pydantic_core._pydantic_core.ValidationError: 1 validation error for HardpyConfig
stand_cloud.api-key
  Extra inputs are not permitted [type=extra_forbidden, input_value='1234567890', input_type=str]
```

Use the correct field name `api_key`.

## Configuration fields description

### common

Common settings.

#### title

Configuration file header.
The [hardpy init](./cli.md#hardpy-init) command writes the default value `HardPy Default config`.
The user can set any value in the `hardpy.toml` file.

#### tests_name

Tests name. The user can change this value with the `hardpy init --tests-name` argument.

#### current_test_config

Tests file configuration name. 
An example of its use can be found on page [Multiple configs](./../examples/multiple_configs.md).

### database

Database settings.

#### storage_type

Storage type. The default is `couchdb`.

- `couchdb`: Stores test results and measurements in a CouchDB database. Requires a running CouchDB instance.
- `json`: Stores test results and measurements in local JSON files. No external database required. 

Files are stored in the `.hardpy` directory in the root of the project.
The user can change this value with the `hardpy init --storage-type` option.

#### storage_path

Path to the storage directory. The default is `.hardpy` in the root of the project.
The user can change this value in the hardpy.toml file using the `storage_path` option. 
Both relative and absolute paths are supported.

```toml
[database]
storage_type = "json"
storage_path = "result"
```

#### user

Database user name. The default is `dev`.
The user can change this value with the `hardpy init --database-user` option.

#### password

Database password. The default is `dev`.
The user can change this value with the `hardpy init --database-password` option.
It is recommended to store the password in the [.env file](#env-file)
as the `HARDPY_DATABASE_PASSWORD` variable.

#### host

Database host name. The default is `localhost`.
The user can change this value with the `hardpy init --database-host` option.

#### port

Database port number. The default is `5984`.
The user can change this value with the `hardpy init --database-port` option.

### frontend

Frontend (operator panel) settings.

#### host

Operator panel host name. The default is `localhost`.
The user can change this value with the `hardpy init --frontend-host` option.

#### port

Operator panel port number. The default is `8000`.
The user can change this value with the `hardpy init --frontend-port` option.

#### language

Language of operator panel. The default is `en`.
Available languages are [there](hardpy_panel.md#languages).

#### full_size_button

Enable full-size start/stop button layout in operator panel.
When set to `true`, the button will be displayed in full-size layout with larger dimensions and centered positioning.
Default is `false`.

#### sound_on

Enable or disable test completion sound notifications.
When set to `true`, sound will play when test execution completes (PASS/FAIL/STOP status).
Default is `false`.

#### measurement_display

Enable or disable measurement display in the operator panel.
When set to `true`, measurements created using `set_case_measurement` will be displayed as tags 
showing name, value, and unit information.
Default is `true`.

#### manual_collect

Enable or disable manual test collection mode in the [operator panel](./hardpy_panel.md#manual-test-selection).
When set to `true`, users can selectively choose which tests to run by checking individual test cases,
and only the selected tests will be executed when starting the test run.
When set to `false`, all discovered tests will run automatically as before.
Default is `false`.

#### test_history

Enable or disable the test history view in the operator panel.
When set to `true`, the operator can view the history of previous test runs.
Default is `false`.

#### auto_scroll

Enable optional auto-scroll and auto-expand behavior in the operator panel.
When set to `true`, suites auto-expand when one of their cases starts running,
auto-close when no case in the suite is active or failed, and the viewport
scrolls the currently running case into view. Scroll is debounced and is
suppressed for three seconds after any operator-driven scroll
(`wheel` / `touchmove` / Page / Home / End / Arrow keys), so a manual
scroll won't get yanked back by the next state update.
Default is `false`. See [auto-scroll demo](./../examples/auto_scroll_demo.md).

#### debug

Enable the frontend debug mode for **HardPy** development.
When set to `true`, the **HardPy** server does not serve the built operator panel,
and the frontend is run by a development server.
Default is `false`.
It is usually set by the `HARDPY_FRONTEND_DEBUG` environment variable,
see [development](./../about/development.md).

#### modal_result

Modal result windows settings for test completion display.

```toml
[frontend.modal_result]
enable = false
auto_dismiss_pass = true
auto_dismiss_timeout = 5
```

##### enable

Enable or disable test completion modal result windows.
When set to `true`, modal windows will display test completion status (PASS/FAIL/STOP) at the end of test execution.
Default is `false`.

##### auto_dismiss_pass

Automatically dismiss PASS result modals after the timeout period.
When set to `true`, PASS results will automatically close without requiring user interaction.
FAIL and STOP results always require manual dismissal.
Default is `true`.

##### auto_dismiss_timeout

Timeout in seconds for auto-dismissing PASS result modals.
Applies only when `auto_dismiss_pass = true`.
Default is `5` seconds.

#### reports_storage_menu

Reports storage status menu settings for the operator panel.
The menu shows the configured cloud storage status and the active local storage backend.

```toml
[frontend.reports_storage_menu]
show_standcloud = true
check_standcloud = true
```

##### show_standcloud

Show or hide the **StandCloud** section in the reports storage menu.
When set to `false`, the operator panel does not display the **StandCloud** block.
Default is `true`.

##### check_standcloud

Enable or disable **StandCloud** status checks in the reports storage menu.
When set to `false`, the menu keeps the **StandCloud** block visible but does not mark
missing **StandCloud** configuration as a storage problem.
Default is `true`.

### stand_cloud

[StandCloud](./stand_cloud.md) settings.

```toml
[stand_cloud]
address = "demo.standcloud.localhost"
connection_only = true
autosync = true
autosync_timeout = 30
api_key = "1234567890"
```

#### address

**StandCloud** service address.
To obtain one, contact **info@everypin.io**.

#### connection_only

Boolean variable, if set to `true`, **HardPy** will check the connection
to the **StandCloud** service at each startup before running tests.
The default value is `false`.

If the connection fails, the tests will not run.

#### autosync

Boolean variable, if set to `true`, **HardPy** will automatically send data 
to **StandCloud** upon completion of testing.

The default value is `false`.

#### autosync_timeout

This is an integer variable greater than 1, representing the time interval 
in minutes between StandCloud synchronization attempts.

The default value is `30`.

#### api_key

**StandCloud** API key.
It is recommended to store the API key in the [.env file](#env-file)
as the `HARDPY_SC_API_KEY` variable, see [StandCloud](./stand_cloud.md#api-key-via-env-file).

### test_configs

Test configurations describes using the `[[test_configs]]` table array. 

#### name

A user-friendly name for the configuration.

#### file

The path to the `pytest.ini` file that defines the specific pytest arguments and test selection for this configuration.

#### description

An optional field to provide a more detailed explanation of the configuration.

### extra args

Users can add their own fields to the hardpy.toml file and use them in test plans. 
Here is an example of how to use them:

```toml
title = "HardPy TOML config"

[database]
user = "dev"
password = "dev"
host = "localhost"
port = 5984

[frontend]
host = "localhost"
port = 8000

[extra_args]
extra_arg_1 = "extra_arg_1"
extra_arg_2 = 2
```

```python
import hardpy

config = hardpy.get_hardpy_config()
print(config.extra_args["extra_arg_1"])
print(config.extra_args["extra_arg_2"])
```
