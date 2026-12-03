# SPDX-FileCopyrightText: 2025-present Brent Pollard <brentjpollard@gmail.com>
#
# SPDX-License-Identifier: MIT
"""SimpleVFX: a simple way to spawn image-based visual effects in PyGame.

Both import styles work::

    from SimpleVFX import VisualEffect, VisualEffectsManager
    from SimpleVFX.SimpleVFX import VisualEffect, VisualEffectsManager
"""
from .__about__ import __version__
from .SimpleVFX import AfterimageEffect, ImageDirection, VisualEffect, VisualEffectsManager

__all__ = ["AfterimageEffect", "ImageDirection", "VisualEffect", "VisualEffectsManager", "__version__"]
