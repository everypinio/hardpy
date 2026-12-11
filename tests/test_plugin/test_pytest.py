from pytest import Pytester


def test_correct_db_url(pytester: Pytester, hardpy_opts: list[str]):
    pytester.makepyfile(
        """
        import pytest

        def test_passed():
            assert True
    """,
    )
    result = pytester.runpytest(*hardpy_opts)
    result.assert_outcomes(passed=1)


def test_hardpy_global_config_mutation(pytester: Pytester, hardpy_opts: list[str]):
    pytester.makepyfile(
        """
        import pytest
        import hardpy as hp

        def test_hardpy_global_config_mutation_toplevel():
            config = hp.get_hardpy_config()
            config.title = "Mutated Hardpy config"
            config_orig = hp.get_hardpy_config()

            assert config.title != config_orig.title, "Global config has been changed"

        def test_hardpy_global_config_mutation_nested():
            config = hp.get_hardpy_config()
            config.database.host = "evil.corp.com"

            config_orig = hp.get_hardpy_config()
            assert (config.database.host != config_orig.database.host,
                "Global config has been changed")
    """,
    )
    result = pytester.runpytest(*hardpy_opts)
    result.assert_outcomes(passed=2)
