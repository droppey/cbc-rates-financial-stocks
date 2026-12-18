import pytest

from study.power import mde, power


def test_power_at_zero_effect_is_alpha():
    assert power(0.02, 15, 0.0) == pytest.approx(0.05, abs=1e-9)


def test_power_matches_known_value():
    # d = 1, n = 10, two-sided 5%: G*Power gives 0.8031
    assert power(1.0, 10, 1.0) == pytest.approx(0.8031, abs=0.001)


def test_power_is_symmetric_in_effect_sign():
    assert power(0.02, 15, -0.01) == pytest.approx(power(0.02, 15, 0.01))


def test_mde_gives_target_power():
    assert power(0.02, 15, mde(0.02, 15)) == pytest.approx(0.8, abs=1e-6)


def test_mde_brackets_small_sample_n2():
    eff = mde(0.02, 2)
    assert eff > 0
    assert power(0.02, 2, eff) == pytest.approx(0.8, abs=1e-6)
