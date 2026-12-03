import os

# Headless: no window and no audio device needed (CI runners have neither).
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import pytest

from SimpleVFX.SimpleVFX import VisualEffectsManager


@pytest.fixture(scope="session", autouse=True)
def display():
    """convert_alpha() needs a display mode set, even a dummy one."""
    pygame.init()
    pygame.display.set_mode((1, 1))
    yield
    pygame.quit()


class Source:
    """A minimal game object: all SimpleVFX needs from a source is a rect."""

    def __init__(self, x=100, y=100, w=40, h=60):
        self.rect = pygame.Rect(x, y, w, h)


@pytest.fixture
def source():
    return Source()


def solid(width, height, colour=(255, 255, 255, 255)):
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    surface.fill(colour)
    return surface


def half_and_half(width=8, height=4):
    """Left half red, right half blue, so a horizontal flip is detectable."""
    surface = solid(width, height, (255, 0, 0, 255))
    surface.fill((0, 0, 255, 255), pygame.Rect(width // 2, 0, width - width // 2, height))
    return surface


@pytest.fixture
def image_dir(tmp_path):
    """A VFX folder with two PNGs and one file that isn't an image."""
    pygame.image.save(half_and_half(8, 4), str(tmp_path / "spark.png"))
    pygame.image.save(solid(10, 6), str(tmp_path / "Smoke.Puff.png"))
    (tmp_path / "notes.txt").write_text("not an image")
    return tmp_path


@pytest.fixture
def manager(image_dir):
    return VisualEffectsManager(str(image_dir), ext=".png", default_time=1.0)


@pytest.fixture
def flat_manager(image_dir):
    return VisualEffectsManager(str(image_dir), ext=".png", generate_mirrors=False, default_time=1.0)
