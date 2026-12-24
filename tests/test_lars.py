"""
Test the FAO-56 Penman-Monteith reference ET in prepare_lars_weather.
"""
import numpy as np
import pytest

from aquacrop.utils import prepare_lars_weather


def test_lars_eto_matches_fao56_eq6(tmp_path):
    # one day: year, jday, max, min, rain, rad (MJ m-2 d-1)
    fp = tmp_path / "one_day.dat"
    fp.write_text("2000\t180\t30.0\t15.0\t0.0\t25.0\n")
    df = prepare_lars_weather(
        str(fp), -1, False,
        order=["year", "jday", "maxTemp", "minTemp", "precip", "rad"],
    )

    # FAO-56 Eq. 6 by hand, with the same simplifications as the function:
    # ea from Tmin, Rs/Rso = 0.77, psychrometric constant 0.054, u2 = 3.4
    def vp(t):
        return 0.6108 * np.exp(17.27 * t / (t + 237.3))

    tmax, tmin, rs, gamma, u2 = 30.0, 15.0, 25.0, 0.054, 3.4
    tmean = (tmax + tmin) / 2
    es = (vp(tmax) + vp(tmin)) / 2
    ea = vp(tmin)
    delta = 4098 * vp(tmean) / (tmean + 237.3) ** 2
    rnl = (4.903e-9 * ((tmax + 273.15) ** 4 + (tmin + 273.15) ** 4) / 2
           * (0.34 - 0.14 * np.sqrt(ea)) * (1.35 * 0.77 - 0.35))
    rn = 0.77 * rs - rnl
    numerator = 0.408 * delta * rn + gamma * 900 / (tmean + 273) * u2 * (es - ea)
    expected = numerator / (delta + gamma * (1 + 0.34 * u2))

    assert df["ReferenceET"].iloc[0] == pytest.approx(expected, rel=1e-9)
    assert expected == pytest.approx(6.151, abs=1e-3)
