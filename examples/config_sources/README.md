# Hardpy configuration sources demo

Example documentation: https://everypinio.github.io/hardpy/examples/config_sources/

To run server with TOML config:

```bash
hardpy run
```

To run server with TOML config, with parameter overriding by `.env`:

```bash
cp example.env .env
hardpy run
```

To run server with TOML config, with parameters overriding by `.env` and environment variables:

```bash
HARDPY_TESTS_NAME="Hello from terminal" \
HARDPY_FRONTEND_PORT=8002 \
HARDPY_SC_API_KEY="cd-friendly-hidden-from-git-example-key" \
hardpy run
```