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


def test_option_default(pytester: Pytester):
    pytester.makepyfile(
        """
        import pytest
        import hardpy as hp

        def test_hardpy_config():
            config = hp.get_config()
            with open("config.json", "w") as fout:
                print(config.dump_model_json(indent=2), file=fout)
    """,
    )
    result = pytester.runpytest("--hardpy-pt")
    result.assert_outcomes(passed=1)
