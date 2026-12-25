from pytest import Pytester


# TODO(zartavr@gmail.com): Delete if hardpy.toml mandatory approach is accepted.
# Reverts PR-305 Fix
def test_pytest_args_propagation(pytester: Pytester, hardpy_opts: list[str]):
    pytester.makepyfile(
        """
        import pytest
        import hardpy as hp

        def test_hardpy_config():
            config = hp.get_hardpy_config()
            assert config.stand_cloud.address == "non-default-address" 
    """,
    )
    result = pytester.runpytest(*hardpy_opts, "--sc-address", "non-default-address")
    result.assert_outcomes(failed=1)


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
