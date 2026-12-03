import pygame
import pytest

from SimpleVFX.SimpleVFX import ImageDirection, VisualEffect


def test_a_source_without_a_rect_is_rejected(manager):
    with pytest.raises(AttributeError):
        VisualEffect(object(), manager.image_master, "spark", ImageDirection.RIGHT)


def test_image_names_are_case_insensitive(flat_manager, source):
    assert VisualEffect(source, flat_manager.image_master, "sPaRk").image is flat_manager.image_master["SPARK"]


class TestMirrorSelection:
    def test_left_picks_the_flipped_image(self, manager, source):
        effect = VisualEffect(source, manager.image_master, "spark", ImageDirection.LEFT)
        assert effect.image is manager.image_master["SPARK"][ImageDirection.LEFT]

    def test_the_first_left_or_right_in_a_list_is_used(self, manager, source):
        effect = VisualEffect(source, manager.image_master, "spark", [ImageDirection.BOTTOM, ImageDirection.LEFT])
        assert effect.image is manager.image_master["SPARK"][ImageDirection.LEFT]

    def test_no_direction_defaults_to_right(self, manager, source):
        effect = VisualEffect(source, manager.image_master, "spark")
        assert effect.image is manager.image_master["SPARK"][ImageDirection.RIGHT]


class TestAlignment:
    # source rect: x=100, y=100, 40x60 -> right=140, bottom=160, centre=(120, 130); SMOKE image is 10x6
    def test_centred_by_default(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke")
        assert effect.rect.center == source.rect.center

    def test_centred_with_an_offset(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke", offset=(5, -3))
        assert effect.rect.center == (source.rect.centerx + 5, source.rect.centery - 3)

    def test_left_aligns_left_edges_plus_offset(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke", ImageDirection.LEFT, offset=(4, 0))
        assert effect.rect.left == source.rect.left + 4

    def test_right_aligns_right_edges_minus_offset(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke", ImageDirection.RIGHT, offset=(4, 0))
        assert effect.rect.right == source.rect.right - 4

    def test_top_and_bottom(self, flat_manager, source):
        top = VisualEffect(source, flat_manager.image_master, "smoke", ImageDirection.TOP, offset=(0, 2))
        bottom = VisualEffect(source, flat_manager.image_master, "smoke", ImageDirection.BOTTOM, offset=(0, 2))
        assert top.rect.top == source.rect.top + 2
        assert bottom.rect.bottom == source.rect.bottom - 2

    def test_a_list_combines_horizontal_and_vertical(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke", [ImageDirection.LEFT, ImageDirection.BOTTOM])
        assert effect.rect.bottomleft == source.rect.bottomleft


class TestTransforms:
    def test_scale_sets_the_size_in_pixels(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke", scale=(30, 12))
        assert effect.image.get_size() == (30, 12) and effect.rect.size == (30, 12)

    def test_alpha(self, flat_manager, source):
        assert VisualEffect(source, flat_manager.image_master, "smoke", alpha=64).image.get_alpha() == 64

    def test_rotation(self, flat_manager, source):
        assert VisualEffect(source, flat_manager.image_master, "smoke", rotation=90).image.get_size() == (6, 10)

    def test_transforms_do_not_touch_the_shared_image(self, flat_manager, source):
        VisualEffect(source, flat_manager.image_master, "smoke", scale=(30, 12), rotation=45)
        assert flat_manager.image_master["SMOKE"].get_size() == (10, 6)


class TestDrawing:
    def test_draw_subtracts_the_screen_offset(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke")
        screen = pygame.Surface((300, 300))
        screen.fill((0, 0, 0))
        effect.draw(screen, (50, 20))
        assert screen.get_at((effect.rect.x - 50, effect.rect.y - 20))[:3] == (255, 255, 255)

    def test_an_unlinked_effect_stays_where_it_spawned(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke")
        spawned_at = effect.rect.topleft
        source.rect.move_ip(50, 50)
        effect.draw(pygame.Surface((300, 300)))
        assert effect.rect.topleft == spawned_at

    def test_a_linked_effect_follows_its_source(self, flat_manager, source):
        effect = VisualEffect(source, flat_manager.image_master, "smoke", linked_to_source=True)
        source.rect.move_ip(50, 50)
        effect.draw(pygame.Surface((300, 300)))
        assert effect.rect.center == source.rect.center
