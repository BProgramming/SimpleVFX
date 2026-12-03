# SimpleVFX

A simple way to spawn image-based visual effects in PyGame.

[![Tests](https://github.com/BProgramming/SimpleVFX/actions/workflows/tests.yml/badge.svg)](https://github.com/BProgramming/SimpleVFX/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/simplevfx)](https://pypi.org/project/simplevfx/)

All classes and functions are thoroughly commented, but please open an Issue if anything is unclear.

Feel free to use this as you like, without credit or charge, if it's helpful. Or to rage at me if it's not. If you do use it, I would love to see how!

## Install

```
pip install simplevfx
```

SimpleVFX needs pygame (2.1 or newer) or pygame-ce, but doesn't install either for you, because both provide the same `pygame` module and would clash. Install whichever your game uses.

## Quick start

```python
from SimpleVFX import VisualEffect, VisualEffectsManager, ImageDirection

# Load every image in a folder once; keys are the file names in uppercase, without extensions.
manager = VisualEffectsManager("assets/vfx", ext=".png", default_time=0.5)

# Spawn an effect at a game object (anything with a pygame.Rect `rect` attribute).
manager.spawn(VisualEffect(player, manager.image_master, "spark", direction=ImageDirection.RIGHT))

# Each frame: count effects down, remove expired ones, and draw the rest.
manager.loop(dtime, screen, screen_offset=(camera_x, camera_y))
```

Run the bundled example with `python -m SimpleVFX.example`.

### Afterimages

`AfterimageEffect` draws a trail of fading copies of any surface between two points, such as the ghosts behind a dashing character. Pass it the sprite frame your object is showing, so the trail matches it:

```python
from SimpleVFX import AfterimageEffect

manager.spawn(AfterimageEffect(player.sprite, start=old_topleft, end=player.rect.topleft, count=6), time=0.1)
```

## Development

```
python -m venv .venv
.venv/bin/pip install -e ".[test]"
.venv/bin/python -m pytest
```

The tests run headless. GitHub Actions runs them on Python 3.10 to 3.13 for every push and pull request, and checks that the built wheel installs and imports.

## Releasing

1. Bump `__version__` in `src/SimpleVFX/__about__.py` and merge it to `master`.
2. Create a GitHub release tagged with that version (`v0.0.3` or `0.0.3`).
3. The **Publish to PyPI** workflow runs the tests, checks the tag matches the version, builds, and uploads to PyPI.

Uploads use PyPI trusted publishing, so no API token is stored in the repo. It needs setting up once on PyPI, under the project's **Manage → Publishing** page, by adding a GitHub publisher with:

| Field | Value |
|---|---|
| Owner | `BProgramming` |
| Repository | `SimpleVFX` |
| Workflow | `publish.yml` |
| Environment | `pypi` |

Thanks,
BProgramming
