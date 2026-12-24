# Don't Wake Dad

It is Christmas Eve. Everybody is asleep, except one of you. Sneak through the
dark house, shake the presents, and be back in bed before anybody knows.

Made with [Sindri](https://github.com/vardirhq/sindri-engine), with the family
from [Family Fighter](https://github.com/sindri-games/fighting).

- **Tiptoe** with a gentle drag, **run** with a long one. Running is loud.
- **Stand still** beside a present to shake it. Three make a good night; there are seven.
- **Dad** is asleep by the fire. Noise wakes him, but he hears little while he snores.
- **Mom** walks round the house with a torch. Hide under a table, among the coats or behind the curtain, and keep still.
- **The dog** is pleased to see you, and wears a bell. Stand still with it for a moment.
- Pale boards creak. Ducks squeak.

Agnes is quiet and slow, Alma fast and loud, Amund in between.

Keys: arrows or `WASD` to tiptoe, with `Shift` to run. `Esc` pauses.

## Building it

Check the engine out beside this repository's parent, at the commit in `.sindri-engine`.

| Where | What |
| --- | --- |
| `tools/house.py` | Walls, furniture, presents, traps and Mom's round, listed once: the model, the collisions and the lines of sight all come from here |
| `tools/scene.py` | Writes the scene, the house's models, the stylesheet, `house.decay` and `poses.decay` |
| `tools/ui.py`, `tools/game.weave` | The screens |
| `tools/ui_art.py`, `tools/audio.py` | The lettering and icons; every sound and both songs |
| `assets/scripts/` | The game: `sneak` (the child), `grownup` (Mom and Dad), `dog`, `director` (screens), `effects`, `camera`, `person` (the joints) |
| `tests/bot.py` | Plays eight nights through the keys: `python3 tests/bot.py path/to/sindri` |

`assets/models/` also holds the family's own models, copied from Family Fighter.
