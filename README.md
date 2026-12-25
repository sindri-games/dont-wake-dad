# Don't Wake Dad

It is almost Christmas. Everybody is asleep, except one of you. Sneak through the
dark house, shake the presents, and be back in bed before anybody knows. Then do
it again tomorrow: there is a door in the calendar for every night, and something
new behind each of them.

Made with [Sindri](https://github.com/vardirhq/sindri-engine), with the family
from [Family Fighter](https://github.com/sindri-games/fighting).

- **Tiptoe** with a gentle drag, **run** with a long one. Running is loud.
- **Stand still** beside a present to shake it. A few make a good night; there are always more.
- **Dad** is asleep by the fire. Noise wakes him, but he hears little while he snores.
- **Mom** walks round the house with a torch. What it lights on the floor is exactly what she sees. Hide under a table or the big bed, among the coats or behind the curtain, and keep still.
- **The dog** is pleased to see you, and wears a bell. Stand still with it for a moment.
- **Dustin** is a robot vacuum cleaner. He hums louder than you tiptoe, and he takes passengers.
- **Grandma** visits on the 21st. She hears nothing, sees everything, and wants a kiss. Loudly.
- **Rabbits** are baby monitors, on the 22nd. Whatever makes a noise inside the circle round one brings Mom, fast. Stand still beside one to switch it off, until she finds it.
- **The power** is out on the 23rd, because Dad plugged in one more string of lights. Everybody is up, and torches are all there is to see by. Dad keeps finding the fuse box: for a moment every light in the house comes on, and everybody can see right across the room.
- **Christmas Eve** goes the other way round: fetch what you made for everybody, carry it to the tree and be back in bed. A big pile rustles. Mom counts on nobody being up; **Santa** hears nothing at all, but his lantern shines all the way round him. Whatever ends up under the tree is unwrapped in the morning.
- Pale boards creak, ducks squeak, and rugs are quiet.

And there are three of you:

- **Agnes** is tiny, quiet and slow. Once a night she gets away with it: nobody can be cross with somebody who was only thirsty. Except Santa, who has heard it before.
- **Amund** always has a rubber duck to throw. Wherever it lands, somebody will come and see. He picks up ducks on tiptoe, his own and everybody else's.
- **Alma** is fast and loud, but slides in her socks: let go of a run, and she glides on without a sound, over the boards that creak as well.

Every night has three stars: one for getting home, one for every present and one
for not being noticed. Five, ten, fifteen, twenty and all twenty-four of them are
worth a hat.

Keys: arrows or `WASD` to tiptoe, with `Shift` to run, and `Space` or `E` to
throw a duck. `Esc` pauses, and `H` on the title changes hats. On a phone the duck has a button: tap it to throw one
ahead, or pull it to where the duck should go.

## Building it

Check the engine out beside this repository's parent, at the commit in `.sindri-engine`.
The tools need Python with Pillow and numpy.

| Where | What |
| --- | --- |
| `tools/house.py` | Walls, furniture, boards that creak and hiding places, listed once: the models, the collisions, the lines of sight and the tests all come from here |
| `tools/nights.py` | Every night: where the presents and the ducks are, who is about, and where they go |
| `tools/scene.py` | Writes the scene, every model, the floor's shaders, the stylesheet, `house.decay`, `nights.decay` and `poses.decay`. Run it after changing anything in `tools/` |
| `tools/rooms.py`, `tools/floors.py` | What the house and the things in it look like; its floors are painted, shadows and all |
| `tools/family.py`, `tools/hats.py`, `tools/poses.py` | The people and their faces; what they get to wear; how they stand |
| `tools/yule.py` | What only turns up at Christmas: the child's own presents, and what everybody makes of them |
| `tools/toy.py`, `tools/cloth.py`, `tools/glb.py` | Rounded shapes, printed cloth, and one mesh with one picture out of all of it |
| `tools/decals.py` | What is drawn on the floor: where Mom sees, how far a noise carries, where to hide |
| `tools/ui.py`, `tools/game.weave` | The screens |
| `tools/ui_art.py`, `tools/calendar_art.py`, `tools/faces.py`, `tools/audio.py` | Lettering and icons; the calendar; portraits, taken in the engine; every sound and song |
| `assets/scripts/` | The game: `sneak` (the child), `ducks`, `grownup` (Mom, Dad and Santa), `dog`, `robot`, `nan`, `monitor`, `power` (every light there is), `yule` (Christmas Eve and the morning after), `director` (the evenings), `hats`, `effects`, `talk`, `overlay`, `camera`, `person` (the joints) |

A frame is drawn on a phone up to three times over, once for each light that
casts shadows, so every model is one mesh with one material and only what can be
seen is awake.

## Testing it

```
cargo test --release --manifest-path tests/runtime/Cargo.toml
```

`tests/runtime` runs the real game without a window. The tests put a
child in all sorts of trouble and see what happens. `cargo run --release --bin nights`
has three bots of different skill play every night, to see how hard they are
(`-- 4 20` for four times each, and only the 20th; `KID=2` for only Alma, and `GAME=` another copy of the game to try something out), and `--bin cost` says where the time in a frame goes.
