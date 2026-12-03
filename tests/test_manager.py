import pygame
import pytest

from SimpleVFX.SimpleVFX import ImageDirection, VisualEffect, VisualEffectsManager


class TestLoading:
    def test_images_are_keyed_by_uppercase_name_up_to_the_first_period(self, flat_manager):
        assert set(flat_manager.image_master) == {"SPARK", "SMOKE"}
        assert flat_manager.image_master["SPARK"].get_size() == (8, 4)

    def test_a_single_extension_filters_files(self, image_dir):
        (image_dir / "extra.bmp").write_bytes(b"")
        manager = VisualEffectsManager(str(image_dir), ext=".png", generate_mirrors=False)
        assert "EXTRA" not in manager.image_master and "NOTES" not in manager.image_master

    def test_a_list_of_extensions_filters_files(self, image_dir):
        pygame.image.save(pygame.Surface((2, 2)), str(image_dir / "glow.bmp"))
        manager = VisualEffectsManager(str(image_dir), ext=[".png", ".bmp"], generate_mirrors=False)
        assert set(manager.image_master) == {"SPARK", "SMOKE", "GLOW"}

    def test_a_path_that_is_not_a_directory_is_rejected(self, tmp_path):
        with pytest.raises(NotADirectoryError):
            VisualEffectsManager(str(tmp_path / "missing"))

    def test_a_directory_with_no_matching_files_is_rejected(self, tmp_path):
        (tmp_path / "readme.txt").write_text("hi")
        with pytest.raises(FileNotFoundError):
            VisualEffectsManager(str(tmp_path), ext=".png")

    def test_mirrors_hold_the_original_facing_right_and_a_flipped_copy_facing_left(self, manager):
        pair = manager.image_master["SPARK"]
        assert set(pair) == {ImageDirection.LEFT, ImageDirection.RIGHT}
        assert pair[ImageDirection.RIGHT].get_at((0, 0))[:3] == (255, 0, 0)
        assert pair[ImageDirection.LEFT].get_at((0, 0))[:3] == (0, 0, 255)


class TestLifetime:
    def test_spawn_uses_the_given_time(self, manager, source):
        effect = VisualEffect(source, manager.image_master, "smoke", ImageDirection.RIGHT)
        manager.spawn(effect, time=0.25)
        assert manager.active_effects[effect] == 0.25

    def test_spawn_falls_back_to_the_default_time(self, manager, source):
        effect = VisualEffect(source, manager.image_master, "smoke", ImageDirection.RIGHT)
        manager.spawn(effect)
        assert manager.active_effects[effect] == 1.0

    def test_spawn_without_any_time_is_rejected(self, image_dir, source):
        manager = VisualEffectsManager(str(image_dir), ext=".png", generate_mirrors=False)
        with pytest.raises(ValueError):
            manager.spawn(VisualEffect(source, manager.image_master, "smoke"))

    def test_manage_counts_down_and_removes_expired_effects(self, flat_manager, source):
        short = VisualEffect(source, flat_manager.image_master, "smoke")
        long = VisualEffect(source, flat_manager.image_master, "spark")
        flat_manager.spawn(short, time=0.1)
        flat_manager.spawn(long, time=1.0)
        flat_manager.manage(0.2)
        assert short not in flat_manager.active_effects
        assert flat_manager.active_effects[long] == pytest.approx(0.8)

    def test_manage_calls_the_optional_hooks(self, flat_manager):
        class Hooked:
            def __init__(self):
                self.spawned_for, self.aged = None, 0.0

            def on_spawn(self, time):
                self.spawned_for = time

            def update(self, dtime):
                self.aged += dtime

            def draw(self, screen, screen_offset=(0.0, 0.0)):
                pass

        effect = Hooked()
        flat_manager.spawn(effect, time=0.5)
        flat_manager.manage(0.1)
        flat_manager.manage(0.1)
        assert effect.spawned_for == 0.5
        assert effect.aged == pytest.approx(0.2)


class TestDrawing:
    def test_draw_blits_every_active_effect(self, flat_manager, source):
        screen = pygame.Surface((300, 300))
        screen.fill((0, 0, 0))
        flat_manager.spawn(VisualEffect(source, flat_manager.image_master, "smoke"), time=1.0)
        flat_manager.draw(screen)
        assert screen.get_at(source.rect.center)[:3] == (255, 255, 255)

    def test_loop_manages_then_draws(self, flat_manager, source):
        screen = pygame.Surface((300, 300))
        screen.fill((0, 0, 0))
        flat_manager.spawn(VisualEffect(source, flat_manager.image_master, "smoke"), time=0.1)
        flat_manager.loop(0.2, screen)
        assert not flat_manager.active_effects
        assert screen.get_at(source.rect.center)[:3] == (0, 0, 0)
