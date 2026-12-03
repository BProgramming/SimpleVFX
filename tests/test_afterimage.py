# SPDX-FileCopyrightText: 2025-present Brent Pollard <brentjpollard@gmail.com>
#
# SPDX-License-Identifier: MIT
import pygame
import pytest

from SimpleVFX.SimpleVFX import AfterimageEffect


@pytest.fixture
def image():
    surface = pygame.Surface((4, 4), pygame.SRCALPHA)
    surface.fill((255, 255, 255, 255))
    return surface


def test_copies_are_spaced_evenly_from_start_towards_end(image):
    effect = AfterimageEffect(image, (0, 0), (60, 30), count=6)
    assert effect.positions == [(0, 0), (10, 5), (20, 10), (30, 15), (40, 20), (50, 25)]


def test_alpha_rises_in_equal_steps_to_max_at_the_front(image):
    effect = AfterimageEffect(image, (0, 0), (60, 0), count=4, min_alpha=40, max_alpha=200)
    assert effect.alphas == [80, 120, 160, 200]


def test_count_below_one_is_rejected(image):
    with pytest.raises(ValueError):
        AfterimageEffect(image, (0, 0), (10, 0), count=0)


def test_the_image_is_copied(image):
    effect = AfterimageEffect(image, (0, 0), (10, 0))
    image.fill((255, 0, 0, 255))
    assert effect.image.get_at((0, 0))[:3] == (255, 255, 255)


def test_draws_each_copy_at_its_alpha_and_nothing_at_the_end(image):
    effect = AfterimageEffect(image, (0, 0), (60, 0), count=6, min_alpha=50, max_alpha=180)
    screen = pygame.Surface((80, 10))
    screen.fill((0, 0, 0))
    effect.draw(screen)
    assert screen.get_at((52, 1))[0] == 180
    assert screen.get_at((2, 1))[0] == int(50 + 130 / 6)
    assert screen.get_at((61, 1))[0] == 0


def test_screen_offset_shifts_the_trail(image):
    effect = AfterimageEffect(image, (20, 0), (40, 0), count=1, max_alpha=255)
    screen = pygame.Surface((40, 10))
    screen.fill((0, 0, 0))
    effect.draw(screen, (10, 0))
    assert screen.get_at((11, 1))[0] == 255 and screen.get_at((21, 1))[0] == 0


def test_fades_evenly_over_its_spawned_time(image, manager):
    effect = AfterimageEffect(image, (0, 0), (60, 0))
    manager.spawn(effect, time=0.10)
    assert effect.opacity == 1.0
    manager.manage(0.05)
    assert effect.opacity == pytest.approx(0.5)
    manager.manage(0.06)
    assert effect not in manager.active_effects and effect.opacity == 0.0


def test_without_fade_it_stays_at_full_strength(image, manager):
    effect = AfterimageEffect(image, (0, 0), (60, 0), fade=False)
    manager.spawn(effect, time=0.10)
    manager.manage(0.09)
    assert effect.opacity == 1.0
