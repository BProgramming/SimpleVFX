import SimpleVFX
from SimpleVFX import SimpleVFX as module
from SimpleVFX.__about__ import __version__


def test_the_main_classes_are_importable_from_the_package():
    for name in ("VisualEffect", "VisualEffectsManager", "AfterimageEffect", "ImageDirection"):
        assert getattr(SimpleVFX, name) is getattr(module, name)


def test_the_package_reports_its_version():
    assert SimpleVFX.__version__ == __version__
    assert all(part.isdigit() for part in __version__.split("."))


def test_image_direction_has_all_four_sides():
    assert {d.name for d in SimpleVFX.ImageDirection} == {"LEFT", "RIGHT", "TOP", "BOTTOM"}
