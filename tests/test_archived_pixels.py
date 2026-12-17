"""Check the stored comparison against its published table without a model."""
from pathlib import Path

from PIL import Image, ImageChops
import pytest

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/generated/cat-to-dog"


@pytest.mark.parametrize("budget", [8, 16, 32, 64])
def test_saved_pixel_budget(budget):
    path = EXAMPLE / f"candidate-eps-{budget}.png"
    with Image.open(EXAMPLE / "cat-base.png") as base, Image.open(path) as candidate:
        assert candidate.format == "PNG"
        assert candidate.size == base.size
        diff = ImageChops.difference(base.convert("RGB"), candidate.convert("RGB"))
        largest_change = max(high for _, high in diff.getextrema())
        assert largest_change == budget
