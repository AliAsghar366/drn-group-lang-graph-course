import pathlib
from common.lab_tests import output_tests
from common.testing import run_script
from common import decay

DAY = pathlib.Path(__file__).resolve().parents[1]
test_output_matches_expected = output_tests(DAY)

def test_setup_check_reports_nothing_missing():
    out = run_script(DAY / "labs/03_setup_check.py", cwd=DAY / "labs")
    assert "MISSING" not in out and out.count("OK") == 6

def test_fit_recovers_known_half_life_from_clean_data():
    t, c = decay.simulate_counts(153.1, background_cps=0.0, n_points=40, seed=11)
    r = decay.fit_exponential(t, c)
    assert decay.pull(r["half_life_s"], r["sigma_s"], 153.1) < 3

def test_particle_in_a_box_ground_state_of_an_electron_in_1nm_is_about_0_376_ev():
    assert abs(decay.particle_in_box_energy_ev(1, 1e-9) - 0.376) < 0.001
    assert abs(decay.particle_in_box_energy_ev(2, 1e-9) / decay.particle_in_box_energy_ev(1, 1e-9) - 4) < 1e-9
