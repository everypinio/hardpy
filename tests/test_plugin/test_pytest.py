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
