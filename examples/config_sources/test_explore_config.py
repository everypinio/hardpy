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
        hardpy.set_message("API key stored in .env (added in .gitignore) - Good")
        assert True
    if config.stand_cloud.api_key == "cd-friendly-hidden-from-git-example-key":
        hardpy.set_message("API key as environment variable - Good")
        assert True
