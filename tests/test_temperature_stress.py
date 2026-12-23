"""
Tests of the temperature stress coefficients for pollination.

AquaCrop reference manual, chapter 3, section 3.12.5: Kspol,h is 1 up to the
heat threshold (Tmax_up), falls below 1 above it, and is 0 from the upper limit
5 degrees higher (Tmax_lo).
"""
import pytest

from aquacrop import Crop
from aquacrop.solution.temperature_stress import temperature_stress

NO_COLD = 20.0  # minimum temperature (degC) that causes no cold stress


@pytest.mark.parametrize(
    "crop_name, threshold", [("Maize", 40), ("PaddyRice", 35), ("Wheat", 35)]
)
def test_heat_stress_between_thresholds(crop_name, threshold):
    crop = Crop(crop_name, planting_date="05/01")
    assert (crop.Tmax_up, crop.Tmax_lo) == (threshold, threshold + 5)

    def ks_heat(temp_max):
        return temperature_stress(crop, temp_max, NO_COLD)[0]

    assert ks_heat(threshold - 1) == 1
    assert ks_heat(threshold) == 1
    assert ks_heat(threshold + 2.5) == pytest.approx(0.5, abs=0.01)
    assert ks_heat(threshold + 5) == 0
    assert ks_heat(threshold + 6) == 0

    stressed = [ks_heat(threshold + d) for d in (1, 2, 3, 4)]
    assert all(0 < ks < 1 for ks in stressed)
    assert stressed == sorted(stressed, reverse=True)


def test_heat_and_cold_stress_are_symmetric():
    """The same distance past either threshold gives the same coefficient."""
    crop = Crop("Maize", planting_date="05/01")
    for past in (0, 1, 2, 3, 4, 5, 6):
        heat, _ = temperature_stress(crop, crop.Tmax_up + past, NO_COLD)
        _, cold = temperature_stress(crop, 25.0, crop.Tmin_up - past)
        assert heat == pytest.approx(cold)
