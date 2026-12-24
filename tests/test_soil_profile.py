"""
Custom soil profile tests: each compartment must belong to the layer whose
depth range contains it.
"""
import pytest

from aquacrop import Soil


@pytest.mark.parametrize(
    "dz, thicknesses, expected_layers",
    [
        # Issue #197: 1.4 + 0.2 < 1.6 in floating point, layer 8 was lost
        ([0.2] * 9, [0.2] * 9, [1, 2, 3, 4, 5, 6, 7, 8, 9]),
        # Issue #185: 0.7 + 0.1 < 0.8 in floating point, layer 8 was lost
        ([0.1] * 12, [0.1] * 12, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]),
        # Deepest compartment of layer 2 was given to layer 3
        ([0.1] * 10, [0.6, 0.3, 0.1], [1, 1, 1, 1, 1, 1, 2, 2, 2, 3]),
    ],
)
def test_layers_cover_their_full_thickness(dz, thicknesses, expected_layers):
    soil = Soil("custom", dz=dz)
    for i, thickness in enumerate(thicknesses):
        soil.add_layer(
            thickness, thWP=0.10 + i / 100, thFC=0.30, thS=0.45,
            Ksat=200, penetrability=100,
        )

    assert soil.profile.Layer.tolist() == expected_layers
    assert soil.profile.th_wp.tolist() == pytest.approx(
        [0.10 + (layer - 1) / 100 for layer in expected_layers]
    )
