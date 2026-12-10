from pytest import Pytester


def test_correct_db_url(pytester: Pytester):
    pytester.makepyfile(
        """
        import pytest

        def test_passed():
            assert True
    """,
    )
    result = pytester.runpytest("--hardpy-pt")
    result.assert_outcomes(passed=1)


def test_pytest_args_propagation(pytester: Pytester):
    pytester.makepyfile(
        """
        import pytest
        import hardpy as hp

        def test_hardpy_config():
            config = hp.get_hardpy_config()
            assert config.stand_cloud.address == "non-default-address" 
    """,
    )
    result = pytester.runpytest("--hardpy-pt", "--sc-address", "non-default-address")
    result.assert_outcomes(passed=1)
