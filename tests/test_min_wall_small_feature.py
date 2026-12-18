"""min_wall_mm must see a thin feature too small for random surface sampling to land on."""
import pytest
from build123d import Box, Pos

from caliper import attest, measure
from caliper.spec import CABLE_CLIP
from parts import cable_clip


def _block_with_fin(t, w=2.0, h=2.0, x=0.0):
    return Box(40, 40, 10) + Pos(x, 0, 5 + h / 2) * Box(w, t, h)


@pytest.mark.parametrize("w,h,x", [(2, 2, 0), (1.5, 1.5, 12), (2, 1, -15)])
def test_tiny_thin_fin_is_measured(w, h, x):
    assert measure.min_wall_mm(_block_with_fin(0.3, w, h, x)) == pytest.approx(0.3, abs=0.01)


def test_tiny_fin_above_floor_still_passes():
    assert measure.min_wall_mm(_block_with_fin(1.0)) >= CABLE_CLIP.min_wall_mm


def test_attester_rejects_clip_with_tiny_thin_fin():
    params = dict(cable_clip.DEFAULT)
    clip = cable_clip.make(params)
    top = clip.bounding_box().max
    part = clip + Pos(top.X - 3, top.Y - 3, top.Z + 0.9) * Box(2, 0.3, 2)
    rows = {r[0]: r for r in attest.run_suite(part, CABLE_CLIP, params, cable_clip.probes(params, CABLE_CLIP)).rows}
    assert not rows["min_wall_mm"][1], rows["min_wall_mm"]
