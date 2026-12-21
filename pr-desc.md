
<!--
Thanks for submitting a PR, your contribution is really appreciated!

Here is a quick checklist that should be present in PRs.

- [ ] Include a detailed PR description with the objectives of the change.
- [ ] Include documentation when adding new features or updating existing.
- [ ] Include new tests or update existing tests if applicable.
- [ ] Update the changelog.md file.
-->

## About

Replace the custom configuration loading and mutation flow with `pydantic-settings` for `HardpyConfig`.

## Benefits

- Load settings from a single model using `hardpy.toml`, `.env`, environment variables, and constructor arguments.
- Define source priority in one place: the return value of `settings_customise_sources()` determines precedence. See [Configuration source priority](#configuration-source-priority).
- Validate configuration values when the settings model is created, with detailed Pydantic validation errors instead of relying on incremental updates to a global config object.
- Keep configuration access consistent across Hardpy components.

## Scope

- `HardpyConfig` now uses `BaseSettings` and a TOML settings source. Settings are loaded in a defined order from constructor arguments, environment variables, `.env`, and the selected `hardpy.toml` file.
- `hardpy.toml` is required when running pytest with the Hardpy plugin (`--hardpy-pt`). The plugin loads it during initialization. Default location of `hardpy.toml` is test run directory, can be specified by `--hardpy-config-file`
- Pytest options that previously modified configuration are deprecated (never work see PR-305 for details); configure those values in `hardpy.toml` instead.
- `get_hardpy_config()` returns a deep copy, so changes made to the returned config during a test run do not alter the global configuration used by Hardpy.
- Calculated configuration values are exposed as properties rather than mutable calculated fields.
- Frontend debug configuration is read through `HardpyConfig` rather than directly from the environment.

The `pydantic-settings` version is constrained to `>=2.15.0, <2.16.0`. Hardpy continues to support Python 3.10 and later (`requires-python = ">=3.10"`).

## Configuration source priority

From lowest to highest priority:

1. Model defaults
2. `hardpy.toml`
3. `.env`
4. Environment variables
5. Constructor arguments

A higher-priority source overrides a value supplied by a lower-priority source.

## Compatibility note

Python 3.10 remains supported.
