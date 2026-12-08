"""Shared parametrised check: every lab's stdout must equal its captured expected_output."""
import pathlib, pytest
from common.testing import run_script, expected

def output_tests(day_dir):
    day = pathlib.Path(day_dir)
    scripts = [p for p in sorted((day / "labs").glob("0*.py")) if (day / "expected_output" / f"{p.stem}.txt").exists()]
    @pytest.mark.parametrize("script", scripts, ids=lambda p: p.stem)
    def test_output_matches_expected(script):
        assert run_script(script, cwd=script.parent) == expected(day / "expected_output" / f"{script.stem}.txt")
    return test_output_matches_expected
