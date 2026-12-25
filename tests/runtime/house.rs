//! The house as the tests know it, a night in it, and somebody to sneak
//! through it who can see, think a few seconds ahead, and be mistaken.

use std::path::{Path, PathBuf};
use std::sync::OnceLock;

use sindri_platform::{GamepadAxis, GamepadButton, InputEvent, Key};
use sindri_runtime::{ProjectRun, StepReport};

pub const STEP: f32 = 1.0 / 60.0;
const TIPTOE: f32 = 1.2;

/// Somebody's way round the house, and how long they look about at each stop.
#[derive(Default)]
pub struct Round {
    pub stops: Vec<usize>,
    pub looks: Vec<f32>,
}

/// What `tools/nights.py` says about one night.
pub struct Tonight {
    pub need: usize,
    /// One for every slot; those off the map are not there.
    pub treats: Vec<[f32; 2]>,
    pub ducks: Vec<[f32; 2]>,
    pub monitors: Vec<[f32; 2]>,
    /// Whether the power is out.
    pub dark: bool,
    /// Whether the presents are the child's own, for under the tree.
    pub giving: bool,
    /// Everybody who may walk about, by the names of their states.
    pub rounds: [Round; WALKERS.len()],
}

/// Whoever can catch a child, as the scripts call them.
pub const WALKERS: [&str; 3] = ["Mom", "Dad", "Santa"];
const DAD: usize = 1;
const SANTA: usize = 2;

impl Tonight {
    pub fn many(&self) -> usize {
        self.treats.iter().filter(|t| t[0] >= 0.0).count()
    }
}

/// What `tools/house.py` says about the house.
pub struct House {
    pub wide: f32,
    pub deep: f32,
    pub solids: Vec<[f32; 4]>,
    pub walls: Vec<[f32; 4]>,
    pub hides: Vec<[f32; 4]>,
    pub creaks: Vec<[f32; 2]>,
    pub lit: Vec<[f32; 3]>,
    pub nodes: Vec<[f32; 2]>,
    /// The one by the fuse box.
    pub fuse: usize,
    /// Where presents are put down, and how near that is near enough.
    pub give: [f32; 3],
    pub nights: Vec<Tonight>,
    /// From one node towards another, which comes next.
    pub routes: Vec<Vec<usize>>,
}

fn rows<const N: usize>(value: &serde_json::Value) -> Vec<[f32; N]> {
    let number = |v: &serde_json::Value| v.as_f64().expect("a number") as f32;
    value
        .as_array()
        .expect("a list")
        .iter()
        .map(|row| std::array::from_fn(|i| number(&row[i])))
        .collect()
}

/// Where the game is: this one, or the copy that `GAME` says.
fn game() -> PathBuf {
    std::env::var_os("GAME").map_or_else(
        || Path::new(env!("CARGO_MANIFEST_DIR")).join("../.."),
        PathBuf::from,
    )
}

impl House {
    fn read() -> Self {
        let text = std::fs::read_to_string(game().join("tests/runtime/house.json"))
            .expect("the house is written down");
        let v: serde_json::Value = serde_json::from_str(&text).expect("house.json reads");
        let list = |v: &serde_json::Value| -> Vec<f32> {
            let numbers = v.as_array().expect("a list").iter();
            numbers
                .map(|n| n.as_f64().expect("a number") as f32)
                .collect()
        };
        Self {
            wide: v["wide"].as_f64().expect("a width") as f32,
            deep: v["deep"].as_f64().expect("a depth") as f32,
            solids: rows(&v["solids"]),
            walls: rows(&v["walls"]),
            hides: rows(&v["hides"]),
            creaks: rows(&v["creaks"]),
            lit: rows(&v["lit"]),
            nodes: rows(&v["nodes"]),
            nights: v["nights"]
                .as_array()
                .expect("nights")
                .iter()
                .map(|n| {
                    let round = |who: &str| {
                        n["rounds"].get(who).map_or_else(Round::default, |r| Round {
                            stops: list(&r["stops"]).iter().map(|s| *s as usize).collect(),
                            looks: list(&r["looks"]),
                        })
                    };
                    Tonight {
                        need: n["need"].as_f64().expect("a number") as usize,
                        treats: rows(&n["treats"]),
                        ducks: rows(&n["ducks"]),
                        monitors: rows(&n["monitors"]),
                        dark: n["dark"].as_bool().expect("a yes or no"),
                        giving: n["giving"].as_bool().expect("a yes or no"),
                        rounds: WALKERS.map(|who| round(&who.to_lowercase())),
                    }
                })
                .collect(),
            fuse: v["fuse"].as_u64().expect("a node") as usize,
            give: std::array::from_fn(|i| v["give"][i].as_f64().expect("a number") as f32),
            routes: v["routes"]
                .as_array()
                .expect("rows")
                .iter()
                .map(|r| list(r).iter().map(|n| *n as usize).collect())
                .collect(),
        }
    }

    /// Whether nothing stands in the way of a look from `a` to `b`.
    pub fn in_view(&self, a: [f32; 2], b: [f32; 2]) -> bool {
        !self.walls.iter().any(|w| crosses(a, b, *w))
    }

    pub fn is_solid(&self, p: [f32; 2], r: f32) -> bool {
        self.solids
            .iter()
            .any(|b| p[0] > b[0] - r && p[0] < b[2] + r && p[1] > b[1] - r && p[1] < b[3] + r)
    }
}

fn crosses(a: [f32; 2], b: [f32; 2], w: [f32; 4]) -> bool {
    let (mut into, mut out) = (0.0_f32, 1.0_f32);
    for i in 0..2 {
        let d = b[i] - a[i];
        if d.abs() < 1e-6 {
            if a[i] < w[i] || a[i] > w[i + 2] {
                return false;
            }
        } else {
            let (one, two) = ((w[i] - a[i]) / d, (w[i + 2] - a[i]) / d);
            into = into.max(one.min(two));
            out = out.min(one.max(two));
        }
    }
    into <= out
}

pub fn house() -> &'static House {
    static HOUSE: OnceLock<House> = OnceLock::new();
    HOUSE.get_or_init(House::read)
}

fn apart(a: [f32; 2], b: [f32; 2]) -> f32 {
    (a[0] - b[0]).hypot(a[1] - b[1])
}

/// The yaw in degrees that looks from `a` to `b`, as the scripts count it.
fn heading(a: [f32; 2], b: [f32; 2]) -> f32 {
    (-(b[1] - a[1])).atan2(b[0] - a[0]).to_degrees()
}

fn swing(from: f32, to: f32) -> f32 {
    let d = (to - from).rem_euclid(360.0);
    if d > 180.0 { d - 360.0 } else { d }
}

// --- A night -------------------------------------------------------------------

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Ending {
    Home,
    Mom,
    Dad,
    Santa,
    /// It was never decided.
    Morning,
}

pub struct Night {
    pub run: ProjectRun,
    /// How long a step is.
    pub dt: f32,
    pub time: f32,
    /// Which of the nights, from 0.
    pub n: usize,
}

impl Night {
    /// The game, just opened, on its title.
    pub fn open(size: [f32; 2]) -> Self {
        let run = ProjectRun::open(&game(), size).expect("the game opens");
        let mut night = Self {
            run,
            dt: STEP,
            time: 0.0,
            n: 0,
        };
        night.run.connect(0);
        night.play(0.2);
        night
    }

    pub fn press(&mut self, key: Key) {
        self.run.key(key, true);
        self.step();
        self.run.key(key, false);
        self.step();
    }

    /// The same with a button of a controller.
    pub fn press_pad(&mut self, button: GamepadButton) {
        self.run.button(0, button, true);
        self.step();
        self.run.button(0, button, false);
        self.step();
    }

    /// Out of bed on night `n` as `kid`: 0 Agnes, 1 Amund, 2 Alma.
    pub fn begin(n: usize, kid: u8) -> Self {
        Self::begin_with(n, kid, 0)
    }

    /// The same, on an evening when the dice fall another way.
    pub fn begin_with(n: usize, kid: u8, luck: u64) -> Self {
        Self::begin_after(0, n, kid, luck)
    }

    /// And after having been carried back that many times.
    pub fn begin_after(fails: u8, n: usize, kid: u8, luck: u64) -> Self {
        Self::begin_on([412.0, 892.0], fails, n, kid, luck)
    }

    /// And on a screen of another shape than a phone's held upright.
    pub fn begin_on(size: [f32; 2], fails: u8, n: usize, kid: u8, luck: u64) -> Self {
        let mut night = Self::open(size);
        night.set("Night.tries", luck as f32);
        night.set("Night.fails", f32::from(fails));
        night.set("Night.kid", f32::from(kid));
        night.set("Night.n", n as f32);
        night.n = n;
        // From the title to its opening, and past that.
        night.press(Key::Enter);
        night.play(0.5);
        night.press(Key::Enter);
        night.begun()
    }

    /// The same on a phone that only manages half as many frames, which is also
    /// how a whole night is played in half the time.
    pub fn slowly(mut self) -> Self {
        self.dt = STEP * 2.0;
        self
    }

    pub fn tonight(&self) -> &'static Tonight {
        &house().nights[self.n]
    }

    /// The same with a thumb, as on a phone.
    pub fn begin_by_touch(kid: u8) -> Self {
        let mut night = Self::open([412.0, 892.0]);
        night.tap(&format!("kid-{kid}"));
        night.tap("go");
        night.play(4.0);
        night.begun()
    }

    fn begun(self) -> Self {
        let mut night = self;
        night.time = 0.0;
        assert!(night.is("Night.live"), "the night begins");
        night
    }

    /// One step of the game, without laying out its screens.
    pub fn step(&mut self) {
        self.report();
    }

    /// The same, and what it reports.
    pub fn report(&mut self) -> StepReport {
        let run = &mut self.run;
        let size = (run.size[0], run.size[1]);
        let report = run
            .session
            .step(&mut run.world, &run.input, size, self.dt)
            .expect("the step runs");
        run.input
            .begin_frame(std::time::Duration::from_secs_f32(self.dt));
        let notes = report.notes();
        assert!(notes.is_empty(), "a step went wrong: {notes:?}");
        self.time += self.dt;
        self.can_be_drawn();
        report
    }

    /// The game stops at a frame with something in it that is flat or nowhere,
    /// which nobody finds out without drawing every one of them.
    fn can_be_drawn(&self) {
        let world = &self.run.world;
        for (entity, thing) in world.entities() {
            let Some(at) = thing.transform_3d else {
                continue;
            };
            let known = at
                .position
                .iter()
                .chain(&at.rotation)
                .chain(&at.scale)
                .all(|v| v.is_finite());
            let fine = known && at.scale.iter().product::<f32>().abs() > 1e-9;
            assert!(
                fine || !world.is_active(entity),
                "{:?} cannot be drawn: {at:?}",
                thing.name
            );
        }
    }

    pub fn play(&mut self, seconds: f32) {
        for _ in 0..(seconds / self.dt).round() as u32 {
            self.step();
        }
    }

    pub fn get(&self, name: &str) -> f32 {
        self.run.board(name)
    }

    pub fn is(&self, name: &str) -> bool {
        self.get(name) > 0.5
    }

    pub fn set(&mut self, name: &str, value: f32) {
        self.run.set_board(name, value);
    }

    /// Pushes the stick, right and down.
    pub fn push(&mut self, x: f32, z: f32) {
        self.run.axis(0, GamepadAxis::LeftX, x);
        self.run.axis(0, GamepadAxis::LeftY, z);
    }

    /// Puts a finger on something on the screen, and takes it off again.
    pub fn tap(&mut self, id: &str) {
        self.run.present().expect("it lays out");
        let entity = self.run.entity(id).expect("it exists");
        let [x, y] = self.run.on_screen(entity).expect("it is on the screen");
        self.run
            .input
            .apply(InputEvent::TouchStarted { id: 1, x, y });
        for _ in 0..6 {
            self.step();
            self.run.present().expect("it lays out");
        }
        self.run.input.apply(InputEvent::TouchEnded { id: 1 });
        self.step();
        self.step();
    }

    /// Whether a thing is there to be seen.
    pub fn shows(&self, id: &str) -> bool {
        self.run
            .world
            .is_active(self.run.entity(id).expect("it exists"))
    }

    /// Where a thing is in the house, whatever it is a part of.
    pub fn place(&self, id: &str) -> [f32; 3] {
        self.run
            .world
            .world_transform(self.run.entity(id).expect("it exists"))
            .expect("it is somewhere")
            .position
    }

    /// Where somebody in the house is on the screen, half of whose height is 1.
    pub fn in_picture(&self, x: f32, z: f32) -> [f32; 2] {
        let (sin, cos) = self.get("Shot.pitch").to_radians().sin_cos();
        let [x, y, z] = [
            x - self.get("Shot.at_x"),
            0.8 - self.get("Shot.at_y"),
            z - self.get("Shot.at_z"),
        ];
        let deep = (y * sin - z * cos) * 0.268;
        [x / deep, (y * cos + z * sin) / deep]
    }

    pub fn child(&self) -> [f32; 2] {
        [self.get("Night.x"), self.get("Night.z")]
    }

    pub fn put_child(&mut self, x: f32, z: f32) {
        self.set("Night.x", x);
        self.set("Night.z", z);
    }

    pub fn ending(&self) -> Ending {
        match self.get("Won.how").round() as u8 {
            1 => Ending::Home,
            2 => Ending::Mom,
            3 => Ending::Dad,
            5 => Ending::Santa,
            _ => Ending::Morning,
        }
    }
}

// --- Somebody to sneak ------------------------------------------------------------

/// How good somebody is at this.
#[derive(Clone, Copy, Debug)]
pub struct Skill {
    /// How long they take to see what is going on, in seconds.
    pub delay: f32,
    /// Whether they have learned Mom's round.
    pub knows_round: bool,
    /// Whether they wait for a snore before making a noise.
    pub minds_snore: bool,
    /// How many presents they want beyond what will do.
    pub greed: usize,
    /// How far from the edge of her sight they like to be, in metres.
    pub wary: f32,
    /// How long it takes them to think of standing still for the dog.
    pub shy: f32,
}

pub const EXPERT: Skill = Skill {
    delay: 0.15,
    knows_round: true,
    minds_snore: true,
    greed: 7,
    wary: 0.5,
    shy: 0.3,
};
pub const GOOD: Skill = Skill {
    delay: 0.3,
    knows_round: true,
    minds_snore: true,
    greed: 1,
    wary: 0.5,
    shy: 0.6,
};
pub const NEW: Skill = Skill {
    delay: 0.45,
    knows_round: false,
    minds_snore: false,
    greed: 0,
    wary: 0.2,
    shy: 2.5,
};

const CELL: f32 = 0.3;
/// How long one square takes, on tiptoe and at a run.
const SLICE: f32 = 0.25;
const DASH: f32 = 0.125;
const SLICES: usize = 30;
/// Of two ways that take as long, the one that gets somewhere first.
const SOONER: f32 = 0.002;
/// How far a baby monitor hears; and what a bot is after, besides the presents
/// by their numbers: bed, the
/// tree with what they carry, or to switch one of those off.
const LISTENS: f32 = 1.9;
/// At the fuse box: how long Dad fumbles, how long the lights stay on after
/// that, and how long he then needs to get over it.
const FUMBLES: f32 = 1.9;
const BLAZE: f32 = 1.7;
const SULKS: f32 = 1.2;
const FUSE: u8 = 12;
const BED: usize = 1000;
const TREE: usize = 1500;
const RABBITS: usize = 2000;
/// How many presents of their own somebody carries at a time.
const ARMFUL: usize = 4;

#[derive(Clone, Copy, Default)]
struct Grownup {
    at: [f32; 2],
    yaw: f32,
    /// Where they are walking to now, and where they are going.
    to: [f32; 2],
    goal: [f32; 2],
    pace: f32,
    up: bool,
    mode: u8,
    stop: usize,
}

/// Grandma, on her sofa: whether she is up to it, for how much longer, and
/// where she is in looking about.
#[derive(Clone, Copy, Default)]
struct Nan {
    on: bool,
    awake: bool,
    left: f32,
    clock: f32,
}

#[derive(Clone, Copy, Default)]
struct Seen {
    who: [Grownup; WALKERS.len()],
    nan: Nan,
    /// The baby monitors that are listening, one bit each.
    rabbits: u8,
    /// How long Dad has been at the fuse box, and for how much longer the
    /// lights are on.
    fuse: f32,
    blaze: f32,
}

/// What somebody can see for one slice of the time ahead.
#[derive(Clone, Copy)]
struct Look {
    from: usize,
    at: [f32; 2],
    yaw: f32,
    /// How much further round they may be looking, for all one knows.
    spread: f32,
    far: f32,
    wide: f32,
    /// Whether whoever stands in a light is seen from further off.
    pools: bool,
    /// How bad it is to be seen by them.
    worth: f32,
}

/// The floor in squares, and which squares see which.
struct Floor {
    across: usize,
    down: usize,
    free: Vec<bool>,
    cover: Vec<bool>,
    /// Where it squeaks or creaks, for every night.
    noisy: Vec<Vec<f32>>,
    /// Which baby monitors would hear it, one bit each.
    heard: Vec<Vec<u8>>,
    sees: Vec<u64>,
    ways: Vec<Vec<u32>>,
}

impl Floor {
    fn at(&self, i: usize) -> [f32; 2] {
        [
            ((i % self.across) as f32 + 0.5) * CELL,
            ((i / self.across) as f32 + 0.5) * CELL,
        ]
    }

    fn square(&self, p: [f32; 2]) -> usize {
        let x = ((p[0] / CELL) as usize).min(self.across - 1);
        let z = ((p[1] / CELL) as usize).min(self.down - 1);
        z * self.across + x
    }

    fn in_view(&self, a: usize, b: usize) -> bool {
        let bit = a * self.free.len() + b;
        self.sees[bit / 64] >> (bit % 64) & 1 == 1
    }

    /// The nearest square one can stand on.
    fn nearest(&self, p: [f32; 2]) -> usize {
        let i = self.square(p);
        if self.free[i] {
            return i;
        }
        let all = 0..self.free.len();
        all.filter(|i| self.free[*i])
            .min_by(|a, b| apart(self.at(*a), p).total_cmp(&apart(self.at(*b), p)))
            .expect("some floor")
    }

    fn build() -> Self {
        let h = house();
        let (across, down) = ((h.wide / CELL) as usize, (h.deep / CELL) as usize + 1);
        let n = across * down;
        let mut floor = Self {
            across,
            down,
            free: vec![false; n],
            cover: vec![false; n],
            noisy: vec![vec![0.0; n]; h.nights.len()],
            heard: vec![vec![0; n]; h.nights.len()],
            sees: vec![0; n * n / 64 + 1],
            ways: vec![vec![]; n],
        };
        for i in 0..n {
            let p = floor.at(i);
            floor.free[i] = !h.is_solid(p, 0.2);
            floor.cover[i] = h.hides.iter().any(|s| apart(p, [s[0], s[1]]) < s[2] - 0.12)
                || p[0] < 4.85 && p[1] < 2.95;
            for (noisy, night) in floor.noisy.iter_mut().zip(&h.nights) {
                if h.creaks
                    .iter()
                    .any(|c| (p[0] - c[0]).abs() < 0.5 && (p[1] - c[1]).abs() < 0.34)
                {
                    noisy[i] = 1.0;
                }
                if night.ducks.iter().any(|t| apart(p, *t) < 0.4) {
                    noisy[i] = 2.0;
                }
            }
            for (heard, night) in floor.heard.iter_mut().zip(&h.nights) {
                for (k, m) in night.monitors.iter().enumerate() {
                    if apart(p, *m) < LISTENS + 0.2 && h.in_view(*m, p) {
                        heard[i] |= 1 << k;
                    }
                }
            }
        }
        for a in 0..n {
            for b in 0..n {
                if h.in_view(floor.at(a), floor.at(b)) {
                    let bit = a * n + b;
                    floor.sees[bit / 64] |= 1 << (bit % 64);
                }
            }
        }
        for i in 0..n {
            if !floor.free[i] {
                continue;
            }
            let (x, z) = ((i % across) as i32, (i / across) as i32);
            for (dx, dz) in [
                (1, 0),
                (-1, 0),
                (0, 1),
                (0, -1),
                (1, 1),
                (1, -1),
                (-1, 1),
                (-1, -1),
            ] {
                let (nx, nz) = (x + dx, z + dz);
                if nx < 0 || nz < 0 || nx >= across as i32 || nz >= down as i32 {
                    continue;
                }
                let j = nz as usize * across + nx as usize;
                let (side, other) = (
                    z as usize * across + nx as usize,
                    nz as usize * across + x as usize,
                );
                if floor.free[j] && floor.free[side] && floor.free[other] {
                    floor.ways[i].push(j as u32);
                }
            }
        }
        floor
    }
}

fn floor() -> &'static Floor {
    static FLOOR: OnceLock<Floor> = OnceLock::new();
    FLOOR.get_or_init(Floor::build)
}

pub struct Bot {
    skill: Skill,
    n: usize,
    past: Vec<Seen>,
    /// Where the stick is held.
    pub steer: [f32; 2],
    think: f32,
    /// Which present it is after, or `BED`, or one of the `RABBITS`.
    pub goal: usize,
    /// How far every square is from the goal, in slices of tiptoe.
    far: Vec<f32>,
    /// The nearest it has been to it, and for how long it has been no nearer.
    nearest: f32,
    waited: f32,
    dice: u64,
    /// Not everybody sets off at once.
    wait: f32,
    /// How long the dog has been at it, and how long they have kept still.
    dog: f32,
    petted: f32,
    pub opened: Vec<bool>,
}

impl Bot {
    pub fn new(n: usize, skill: Skill, seed: u64) -> Self {
        let dice = seed.wrapping_mul(0x9e37_79b9_7f4a_7c15) | 1;
        let mut bot = Self {
            skill,
            n,
            past: vec![],
            steer: [0.0; 2],
            think: 0.0,
            goal: usize::MAX,
            far: vec![],
            nearest: f32::MAX,
            waited: 0.0,
            dice,
            wait: 0.0,
            dog: 0.0,
            petted: 0.0,
            opened: house().nights[n]
                .treats
                .iter()
                .map(|t| t[0] < 0.0)
                .collect(),
        };
        bot.roll();
        bot.wait = bot.roll() * 6.0;
        bot
    }

    fn roll(&mut self) -> f32 {
        self.dice ^= self.dice << 13;
        self.dice ^= self.dice >> 7;
        self.dice ^= self.dice << 17;
        (self.dice >> 40) as f32 / (1u64 << 24) as f32
    }

    /// Plays until it is decided, or `limit` seconds have gone.
    pub fn play(&mut self, night: &mut Night, limit: f32) -> Ending {
        while night.is("Night.live") && night.time < limit {
            self.steer(night);
            night.step();
        }
        night.push(0.0, 0.0);
        night.ending()
    }

    /// Looks, and holds the stick for the coming step.
    pub fn steer(&mut self, night: &mut Night) {
        self.look(night);
        self.note_opened(night);
        if night.time > self.wait {
            self.act(night);
        }
    }

    fn look(&mut self, night: &Night) {
        let read = |who: &str| Grownup {
            at: [
                night.get(&format!("{who}.x")),
                night.get(&format!("{who}.z")),
            ],
            yaw: night.get(&format!("{who}.yaw")),
            to: [
                night.get(&format!("{who}.to_x")),
                night.get(&format!("{who}.to_z")),
            ],
            goal: [
                night.get(&format!("{who}.goal_x")),
                night.get(&format!("{who}.goal_z")),
            ],
            pace: night.get(&format!("{who}.pace")),
            up: night.is(&format!("{who}.up")),
            mode: night.get(&format!("{who}.mode")) as u8,
            stop: night.get(&format!("{who}.stop")) as usize,
        };
        let nan = Nan {
            on: night.is("Nan.on"),
            awake: night.is("Nan.awake"),
            left: night.get("Nan.left"),
            clock: night.get("Nan.clock"),
        };
        let rabbits = (0..4)
            .map(|k| u8::from(night.is(&format!("Rabbits.on_{k}"))) << k)
            .sum();
        let blaze = if night.is("Power.blaze") {
            night.get("Power.left")
        } else {
            0.0
        };
        let fuse = if night.is("Power.trying") {
            (night.get("Power.soon") - 0.88) / 0.12 * FUMBLES
        } else {
            FUMBLES + BLAZE - blaze
        };
        self.past.push(Seen {
            who: WALKERS.map(read),
            nan,
            rabbits,
            fuse,
            blaze,
        });
    }

    /// Where somebody will be and look, slice by slice, as far as can be told,
    /// and in which of them they will have the lights on.
    fn guess(
        &self,
        which: usize,
        who: Grownup,
        round_of: &Round,
        slice: f32,
        fuse: f32,
        blaze: &mut [bool],
    ) -> Vec<Look> {
        let h = house();
        // A torch, or a lantern that shines all round.
        let (far, wide) = if which == SANTA {
            (2.7, 180.0)
        } else {
            (4.8, 31.0)
        };
        let pools = which != SANTA && !h.nights[self.n].dark;
        let (mut at, mut yaw, mut to, mut goal) = (who.at, who.yaw, who.to, who.goal);
        let mut stop = who.stop;
        let mut pause = 0.0;
        let mut spread = 0.0_f32;
        // 2 on the round, 3 looking about, 4 wondering, 5 coming, 6 searching.
        let mut round = who.mode == 2 || who.mode == 3 || who.mode == FUSE;
        let mut fuse = (who.mode == FUSE).then_some(fuse.max(0.0));
        match who.mode {
            3 => pause = 1.0,
            4 => pause = 0.4,
            6 => pause = 1.5,
            _ => {}
        }
        if who.mode == FUSE && !round_of.stops.is_empty() {
            goal = h.nodes[round_of.stops[stop]];
            to = goal;
        }
        if who.mode == 3 && self.skill.knows_round && !round_of.stops.is_empty() {
            // The next stop is already on her mind.
            goal = h.nodes[round_of.stops[stop]];
            to = goal;
        }
        let node = |p: [f32; 2]| {
            (0..h.nodes.len())
                .min_by(|a, b| apart(h.nodes[*a], p).total_cmp(&apart(h.nodes[*b], p)))
                .expect("a node")
        };
        let mut out = vec![];
        let mut before = yaw;
        for lights in blaze.iter_mut().take(SLICES) {
            // Whoever turns sweeps a torch across everything in between.
            let turn = swing(before, yaw);
            out.push(Look {
                from: floor().square(at),
                at,
                yaw: before + turn / 2.0,
                spread: spread.max(turn.abs() / 2.0),
                far,
                wide,
                pools,
                worth: 1.0,
            });
            before = yaw;
            let mut left = slice;
            // Never more than a few turns in one slice.
            for _ in 0..6 {
                if left <= 0.0 {
                    break;
                }
                if let Some(since) = fuse {
                    // Fumbling, then lights, then none, and he gets over it.
                    let next = [FUMBLES, FUMBLES + BLAZE, FUMBLES + BLAZE + SULKS]
                        .into_iter()
                        .find(|t| *t > since + 0.001);
                    let Some(next) = next else {
                        fuse = None;
                        continue;
                    };
                    let some = (next - since).min(left);
                    yaw = if since < FUMBLES - 0.001 { 90.0 } else { -80.0 };
                    spread = 0.0;
                    *lights |= (FUMBLES - 0.001..FUMBLES + BLAZE - 0.001).contains(&since);
                    fuse = Some(since + some);
                    left -= some;
                    continue;
                }
                if pause > 0.0 {
                    let some = f32::min(pause, left);
                    pause -= some;
                    left -= some;
                    spread = if round { 50.0 } else { 80.0 };
                    continue;
                }
                let d = apart(at, to);
                if d > 0.05 {
                    spread = 0.0;
                    yaw = heading(at, to);
                    let some = (who.pace.max(0.5) * left).min(d);
                    at = [
                        at[0] + (to[0] - at[0]) / d * some,
                        at[1] + (to[1] - at[1]) / d * some,
                    ];
                    left -= some / who.pace.max(0.5);
                    continue;
                }
                if apart(at, goal) > 0.1 {
                    // Another corner on the way there.
                    let (here, last) = (node(at), node(goal));
                    to = if here == last {
                        goal
                    } else {
                        h.nodes[h.routes[here][last]]
                    };
                    continue;
                }
                if !round {
                    // Had a look, found nobody, and back to the round.
                    pause = 2.6;
                    round = true;
                    if round_of.stops.is_empty() {
                        break;
                    }
                    goal = h.nodes[round_of.stops[stop]];
                    to = h.nodes[node(at)];
                    continue;
                }
                if !self.skill.knows_round || round_of.stops.is_empty() {
                    // Anybody's guess: looking about, here.
                    spread = 60.0;
                    break;
                }
                pause = round_of.looks[stop];
                if house().nights[self.n].dark && round_of.stops[stop] == h.fuse {
                    fuse = Some(0.0);
                }
                stop = (stop + 1) % round_of.stops.len();
                goal = h.nodes[round_of.stops[stop]];
                to = goal;
            }
        }
        out
    }

    fn act(&mut self, night: &mut Night) {
        self.think -= night.dt;
        if self.think <= 0.0 {
            self.think = 0.15;
            self.steer = self.decide(night);
        }
        // Letting go of a run is a slide in Alma's socks. Whoever would rather
        // stop takes a few steps first.
        let (vx, vz, speed) = (
            night.get("Night.vx"),
            night.get("Night.vz"),
            night.get("Night.speed"),
        );
        if self.steer == [0.0, 0.0]
            && night.get("Night.kid") == 2.0
            && speed > 1.3
            && !night.is("Night.sliding")
        {
            night.push(vx / speed * 0.3, vz / speed * 0.3);
            return;
        }
        night.push(self.steer[0], self.steer[1]);
    }

    fn aim(&mut self, goal: usize, targets: &[usize]) {
        if self.goal == goal {
            return;
        }
        self.goal = goal;
        self.nearest = f32::MAX;
        self.waited = 0.0;
        // Dijkstra, with the noisy squares a way round if there is one.
        let f = floor();
        self.far = vec![f32::MAX; f.free.len()];
        let mut heap = std::collections::BinaryHeap::new();
        for t in targets {
            self.far[*t] = 0.0;
            heap.push((std::cmp::Reverse(0u32), *t));
        }
        while let Some((std::cmp::Reverse(d), i)) = heap.pop() {
            let d = d as f32 / 1000.0;
            if d > self.far[i] + 0.001 {
                continue;
            }
            for j in &f.ways[i] {
                let j = *j as usize;
                let cost =
                    d + apart(f.at(i), f.at(j)) / (TIPTOE * SLICE) + f.noisy[self.n][i] * 8.0;
                if cost < self.far[j] {
                    self.far[j] = cost;
                    heap.push((std::cmp::Reverse((cost * 1000.0) as u32), j));
                }
            }
        }
    }

    fn decide(&mut self, night: &Night) -> [f32; 2] {
        let (tonight, f) = (&house().nights[self.n], floor());
        let me = night.child();
        let back = ((self.skill.delay / night.dt) as usize).min(self.past.len() - 1);
        let seen = self.past[self.past.len() - 1 - back];
        let got = night.get("Night.got") as usize;
        let here = f.nearest(me);

        // What next: the nearest present, or bed.
        let near = |i: usize| {
            (0..f.free.len())
                .filter(|s| f.free[*s] && apart(f.at(*s), tonight.treats[i]) < 0.7)
                .collect::<Vec<_>>()
        };
        let shaking = night.get("Night.at");
        let (want, load) = (
            (tonight.need + self.skill.greed).min(tonight.many()),
            night.get("Night.load") as usize,
        );
        if load > 0 && (got + load >= want || load >= ARMFUL || self.goal == TREE) {
            let [x, z, near] = house().give;
            let tree: Vec<usize> = (0..f.free.len())
                .filter(|s| f.free[*s] && apart(f.at(*s), [x, z]) < near - 0.15)
                .collect();
            self.aim(TREE, &tree);
        } else if got >= want {
            let bed: Vec<usize> = (0..f.free.len())
                .filter(|s| f.free[*s] && f.at(*s)[0] < 4.6 && f.at(*s)[1] < 2.8)
                .collect();
            self.aim(BED, &bed);
        } else if self.goal >= RABBITS
            && self.goal < usize::MAX
            && seen.rabbits >> (self.goal - RABBITS) & 1 == 1
        {
            // Still listening.
        } else if self.goal >= BED || self.opened[self.goal] {
            let mut best = (f32::MAX, 0);
            for i in 0..tonight.treats.len() {
                if self.opened[i] {
                    continue;
                }
                self.aim(i, &near(i));
                if self.far[here] < best.0 {
                    best = (self.far[here], i);
                }
                self.goal = usize::MAX;
            }
            self.aim(best.1, &near(best.1));
        }
        // Nothing is shaken beside a rabbit that listens.
        if self.goal < BED {
            let treat = tonight.treats[self.goal];
            let by = |m: &[f32; 2]| apart(*m, treat) < LISTENS + 0.1 && house().in_view(*m, treat);
            if let Some(k) = (0..tonight.monitors.len())
                .find(|k| seen.rabbits >> k & 1 == 1 && by(&tonight.monitors[*k]))
            {
                let beside: Vec<usize> = (0..f.free.len())
                    .filter(|s| f.free[*s] && apart(f.at(*s), tonight.monitors[k]) < 0.6)
                    .collect();
                self.aim(RABBITS + k, &beside);
            }
        }
        // Nobody waits for ever: the longer it takes, the more they dare.
        if self.far[here] < self.nearest - 0.5 {
            self.nearest = self.far[here];
            self.waited = 0.0;
        }
        self.waited += 0.15;
        let treat = self.goal < BED;
        let there = self.far[here] <= 0.01;
        // With a dog about there is no sneaking anywhere, so it comes first.
        if night.is("Pup.up") {
            self.dog += 0.15;
            let by = apart(me, [night.get("Pup.x"), night.get("Pup.z")]) < 1.6;
            if by && self.dog > self.skill.shy && self.petted < 3.0 && !self.danger_soon(seen, here)
            {
                self.petted += 0.15;
                return [0.0, 0.0];
            }
        } else {
            (self.dog, self.petted) = (0.0, 0.0);
        }
        // On the right square, and still half a step off.
        if treat
            && there
            && shaking < 0.0
            && night.get("Night.speed") < 0.3
            && !self.danger_soon(seen, here)
        {
            let [x, z] = tonight.treats[self.goal];
            let d = apart(me, [x, z]);
            if d > 0.74 {
                return [(x - me[0]) / d * 0.5, (z - me[1]) / d * 0.5];
            }
        }

        // A noise now is a noise he hears, or not.
        if treat
            && !tonight.giving
            && there
            && shaking as usize == self.goal
            && self.skill.minds_snore
            && !seen.who[DAD].up
        {
            let d = apart(tonight.treats[self.goal], [11.85, 4.9])
                * if tonight.treats[self.goal][0] < 10.0 {
                    1.4
                } else {
                    1.0
                };
            let quiet = night.is("Night.snoring");
            let wake = night.get("Night.wake");
            // Whoever is after every star leaves nothing to be heard.
            if d < 2.5
                && !quiet
                && (wake > 0.15 || self.skill.greed > 2)
                && night.get("Night.part") < 0.99
            {
                // Shuffle on the spot, so that nothing rattles.
                if !self.danger_soon(seen, here) {
                    let a = night.time * 9.0;
                    return [a.cos() * 0.4, a.sin() * 0.4];
                }
            }
        }
        self.plan(night, seen, here, me)
    }

    fn danger_soon(&self, seen: Seen, here: usize) -> bool {
        self.ways(seen, SLICE)
            .iter()
            .any(|w| w.iter().take(6).any(|w| self.seen_from(*w, here) > 0.0))
    }

    /// Where everybody who is up will be, slice by slice.
    fn ways(&self, seen: Seen, slice: f32) -> Vec<Vec<Look>> {
        let tonight = &house().nights[self.n];
        let up = seen
            .who
            .iter()
            .zip(&tonight.rounds)
            .enumerate()
            .filter(|(_, (g, _))| g.up);
        let mut blaze: Vec<bool> = (0..SLICES).map(|t| t as f32 * slice < seen.blaze).collect();
        let mut out: Vec<_> = up
            .map(|(which, (g, round))| self.guess(which, *g, round, slice, seen.fuse, &mut blaze))
            .collect();
        // With the lights on, everybody sees far and wide.
        for looks in &mut out {
            for (look, _) in looks.iter_mut().zip(&blaze).filter(|(_, lights)| **lights) {
                (look.far, look.wide) = (8.0, 55.0);
            }
        }
        if seen.nan.on {
            out.push(self.guess_nan(seen.nan, slice));
        }
        out
    }

    /// Grandma knits for 5.2 s, looking about, and nods for 5.7. Whoever has
    /// not learned that goes by what she does now.
    fn guess_nan(&self, nan: Nan, slice: f32) -> Vec<Look> {
        let at = [12.2, 7.5];
        let from = floor().square([12.2, 7.4]);
        let (mut awake, mut left, mut clock) = (nan.awake, nan.left, nan.clock);
        (0..SLICES)
            .map(|_| {
                let yaw = 90.0 + (clock * 1.05).sin() * 40.0;
                let look = Look {
                    from,
                    at,
                    yaw,
                    spread: 0.0,
                    far: if awake { 5.6 } else { 0.0 },
                    wide: 29.0,
                    pools: false,
                    worth: 1.0,
                };
                left -= slice;
                if awake {
                    clock += slice;
                }
                if left <= 0.0 && self.skill.knows_round {
                    awake = !awake;
                    left += if awake { 5.2 } else { 5.7 };
                }
                look
            })
            .collect()
    }

    /// How bad it is to be on a square for a slice, somebody looking like that.
    fn seen_from(&self, look: Look, i: usize) -> f32 {
        let f = floor();
        let p = f.at(i);
        let d = apart(look.at, p);
        if look.far <= 0.0 {
            return 0.0;
        }
        let lit = look.pools
            && look.far < 5.0
            && house().lit.iter().any(|l| apart(p, [l[0], l[1]]) < l[2]);
        let (reach, wide) = if lit {
            (8.0, 55.0)
        } else {
            (look.far, look.wide)
        };
        if d > reach + self.skill.wary || !f.in_view(look.from, i) {
            return if d < 0.9 { 30.0 * look.worth } else { 0.0 };
        }
        if d < 1.0 {
            return 40.0 * look.worth;
        }
        let off = swing(look.yaw, heading(look.at, p)).abs();
        let slack = wide + look.spread + (self.skill.wary / d).atan().to_degrees();
        if off > slack {
            return if d < 1.6 { 3.0 * look.worth } else { 0.0 };
        }
        (8.0 + 22.0 * (1.0 - d / (reach + 1.0)).max(0.0)) * look.worth
    }

    /// The best few seconds from here: closer to the goal, out of sight.
    fn plan(&mut self, night: &Night, seen: Seen, here: usize, me: [f32; 2]) -> [f32; 2] {
        let f = floor();
        let n = f.free.len();
        let nerve = (1.0 - (self.waited - 6.0).max(0.0) * 0.04).clamp(0.25, 1.0);
        // Somebody after them, and near: this is what running is for.
        let hunted = seen
            .who
            .iter()
            .any(|g| g.up && (4..=5).contains(&g.mode) && apart(g.at, me) < 6.0)
            || ["Mom.sure", "Dad.sure", "Santa.sure", "Nan.sure"]
                .iter()
                .any(|n| night.get(n) > 0.3);
        // And so is a moment when nobody minds them, unless it wakes him.
        let free = night.get("Night.spared") > 0.4;
        let hunted = hunted && !free || free && (seen.who[DAD].up || apart(me, [11.85, 4.9]) > 3.6);
        let slice = if hunted { DASH } else { SLICE };
        let ways = if free { vec![] } else { self.ways(seen, slice) };
        let noisy = &f.noisy[self.n];
        let mut cost = vec![f32::MAX; n];
        let mut first = vec![(here as u32, false); n];
        cost[here] = 0.0;
        let hears = |i: usize, loud: f32| {
            let p = f.at(i);
            let far = |g: &Grownup| {
                apart(g.at, p)
                    * if f.in_view(f.square(g.at), i) {
                        1.0
                    } else {
                        1.4
                    }
            };
            // He hears asleep as well, if less, and Santa hears nothing.
            seen.who.iter().take(SANTA).enumerate().any(|(who, g)| {
                if who == DAD && !g.up {
                    far(g) * 1.5 < loud
                } else {
                    g.up && far(g) < loud
                }
            })
        };
        // What a pile sounds like at every step.
        let rustle = (night.get("Night.load") - 2.0).max(0.0) * 0.45;
        let tells = |i: usize| f.heard[self.n][i] & seen.rabbits != 0;
        let mut reach = vec![here];
        for t in 0..SLICES {
            let mut next = vec![f32::MAX; n];
            let mut from = vec![(here as u32, false); n];
            let mut touched = vec![];
            let bad: Vec<f32> = vec![-1.0; n];
            let mut bad = bad;
            let mut danger = |i: usize| {
                if bad[i] < 0.0 {
                    bad[i] = nerve
                        * ways
                            .iter()
                            .map(|w| self.seen_from(w[(t + 1).min(SLICES - 1)], i))
                            .sum::<f32>();
                }
                bad[i]
            };
            for i in &reach {
                let i = *i;
                let base = cost[i];
                // Waiting, which hides in some places and is noticed less in all.
                let mut wait = danger(i) * if f.cover[i] { 0.02 } else { 0.7 };
                if f.cover[i] && t == 0 {
                    wait += danger(i) * 0.1;
                }
                let idle = if self.far[i] <= 0.01 { 0.0 } else { 1.0 };
                let c = base + wait + idle + self.far[i] * SOONER;
                if c < next[i] {
                    if next[i] == f32::MAX {
                        touched.push(i);
                    }
                    next[i] = c;
                    from[i] = if t == 0 { (i as u32, false) } else { first[i] };
                }
                for j in &f.ways[i] {
                    let j = *j as usize;
                    let long = apart(f.at(i), f.at(j)) / (TIPTOE * SLICE);
                    let mut noise = 0.0;
                    if noisy[j] > 0.0 && noisy[i] < noisy[j] {
                        noise = if tells(j) || hears(j, if noisy[j] > 1.5 { 5.4 } else { 3.6 }) {
                            14.0
                        } else {
                            1.5
                        };
                    }
                    if rustle > 0.0 && hears(j, rustle) {
                        noise += 4.0;
                    }
                    if hunted && tells(j) && !tells(i) {
                        noise += 4.0;
                    }
                    let c = base + danger(j) * long + long + noise + self.far[j] * SOONER;
                    if c < next[j] {
                        if next[j] == f32::MAX {
                            touched.push(j);
                        }
                        next[j] = c;
                        from[j] = if t == 0 { (j as u32, true) } else { first[i] };
                    }
                }
            }
            cost = next;
            first = from;
            reach = touched;
        }
        let best = reach
            .into_iter()
            .min_by(|a, b| {
                (cost[*a] + self.far[*a] * 1.02).total_cmp(&(cost[*b] + self.far[*b] * 1.02))
            })
            .expect("somewhere to be");
        let (to, moves) = first[best];
        if !moves {
            // Into the middle of a hiding place, or simply still.
            return [0.0, 0.0];
        }
        let to = f.at(to as usize);
        let d = apart(me, to);
        let push = if hunted { 1.0 } else { 0.6 };
        if d < 0.05 {
            [0.0, 0.0]
        } else {
            [(to[0] - me[0]) / d * push, (to[1] - me[1]) / d * push]
        }
    }

    fn note_opened(&mut self, night: &Night) {
        let taken = night.get("Night.taken") as u32;
        for (i, treat) in night.tonight().treats.iter().enumerate() {
            self.opened[i] = treat[0] < 0.0 || taken >> i & 1 == 1;
        }
    }
}
