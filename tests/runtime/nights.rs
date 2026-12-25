//! Every night, many times, by players of different skill, to see how hard they
//! are: cargo run --release --bin nights -- [times each] [only this day]
//! KID=2 plays them as Alma only, WHERE=1 lists those that went wrong, and with
//! FAILS=3 they have all been carried back three times before.

use std::sync::Mutex;
use std::sync::atomic::{AtomicUsize, Ordering};

use house::{Bot, EXPERT, Ending, GOOD, NEW, Night};

struct Played {
    name: &'static str,
    n: usize,
    kid: u8,
    seed: u64,
    ending: Ending,
    got: f32,
    phews: f32,
    noticed: bool,
    time: f32,
    at: [f32; 2],
}

/// One night told second by second, up to its end.
fn tell(name: &str, skill: house::Skill, n: usize, kid: u8, seed: u64) {
    let mut night = Night::begin_with(n, kid, seed).slowly();
    let mut bot = Bot::new(n, skill, seed);
    let mut lines = vec![];
    let mut next = 0.0;
    while night.is("Night.live") && night.time < 180.0 {
        if name == "asleep" {
            night.put_child(2.5, 2.7);
        } else {
            bot.steer(&mut night);
        }
        if night.time >= next {
            next += 0.5;
            let (g, [x, z]) = (|n: &str| night.get(n), night.child());
            lines.push(format!(
                "{:5.1}  me {x:4.1},{z:4.1} push {:+.1},{:+.1} for {:2} hid {}  mom {:4.1},{:4.1} looks {:4.0} mode {} to {:4.1},{:4.1} sure {:.2} sees {}  dad up {} wake {:.2} snores {} sure {:.2}  nan {} {:.2}  santa {:4.1},{:4.1} mode {} sure {:.2}  noticed {}  dustin {:4.1},{:4.1}  has {} at {} part {:.1} opened {}",
                night.time, bot.steer[0], bot.steer[1], bot.goal as i64, g("Night.hidden"), g("Mom.x"), g("Mom.z"), g("Mom.yaw"), g("Mom.mode"), g("Mom.to_x"), g("Mom.to_z"),
                g("Mom.sure"), g("Mom.sees"), g("Night.dad_up"), g("Night.wake"), g("Night.snoring"), g("Dad.sure"), g("Nan.awake"), g("Nan.sure"), g("Santa.x"), g("Santa.z"), g("Santa.mode"), g("Santa.sure"), g("Night.noticed"), g("Dustin.x"), g("Dustin.z"), g("Night.got"), g("Night.at"), g("Night.part"), bot.opened.iter().map(|o| if *o { '#' } else { '.' }).collect::<String>()
            ));
        }
        night.step();
    }
    println!(
        "{name} on the {}th as {kid}, {seed}: {:?}",
        17 + n,
        night.ending()
    );
    let last = std::env::var("LAST")
        .ok()
        .and_then(|n| n.parse().ok())
        .unwrap_or(24);
    for line in &lines[lines.len().saturating_sub(last)..] {
        println!("{line}");
    }
}

fn main() {
    if let Ok(which) = std::env::var("TELL") {
        // TELL="good 18 1 3": who, which day, which child, which seed. An
        // "asleep" one never leaves the bed.
        let mut words = which.split_whitespace();
        let name = words.next().expect("a player").to_owned();
        let skill = match name.as_str() {
            "expert" => EXPERT,
            "good" => GOOD,
            _ => NEW,
        };
        let mut number = || {
            words
                .next()
                .and_then(|n| n.parse::<u64>().ok())
                .expect("a number")
        };
        let (n, kid, seed) = (number() as usize - 17, number() as u8, number());
        return tell(&name, skill, n, kid, seed);
    }
    let mut words = std::env::args()
        .skip(1)
        .filter_map(|n| n.parse::<usize>().ok());
    let many = words.next().unwrap_or(3);
    let only = words.next();
    let players = [("expert", EXPERT), ("good", GOOD), ("new", NEW)];
    let kids = std::env::var("KID")
        .ok()
        .and_then(|n| n.parse::<u8>().ok())
        .map_or(0..3, |kid| kid..kid + 1);
    let fails = std::env::var("FAILS")
        .ok()
        .and_then(|n| n.parse::<u8>().ok())
        .unwrap_or(0);
    let mut jobs = vec![];
    for n in (0..house::house().nights.len()).filter(|n| only.is_none_or(|day| day == n + 17)) {
        for (name, skill) in players {
            for kid in kids.clone() {
                for seed in 0..many {
                    jobs.push((name, skill, n, kid, seed as u64 + 1));
                }
            }
        }
    }
    let next = AtomicUsize::new(0);
    let tenth = (jobs.len() / 10).max(1);
    let done = Mutex::new(vec![]);
    let started = std::time::Instant::now();
    std::thread::scope(|scope| {
        for _ in 0..std::thread::available_parallelism().map_or(4, |n| n.get()) {
            scope.spawn(|| {
                loop {
                    let i = next.fetch_add(1, Ordering::Relaxed);
                    let Some((name, skill, n, kid, seed)) = jobs.get(i).copied() else {
                        break;
                    };
                    if i > 0 && i % tenth == 0 {
                        eprintln!(
                            "{i} of {} after {:.0} s",
                            jobs.len(),
                            started.elapsed().as_secs_f32()
                        );
                    }
                    let mut night = Night::begin_after(fails, n, kid, seed).slowly();
                    let ending = Bot::new(n, skill, seed).play(&mut night, 180.0);
                    done.lock().expect("no panic").push(Played {
                        name,
                        n,
                        kid,
                        seed,
                        ending,
                        got: night.get("Night.got"),
                        phews: night.get("Night.phews"),
                        noticed: night.is("Night.noticed"),
                        time: night.time,
                        at: night.child(),
                    });
                }
            });
        }
    });
    let done = done.into_inner().expect("no panic");
    let played: f32 = done.iter().map(|d| d.time).sum();
    println!(
        "{} nights, {:.0} s of play in {:.0} s",
        done.len(),
        played,
        started.elapsed().as_secs_f32()
    );
    println!(
        "day player    home  Agnes Amund Alma   by Mom Dad Santa  morning  presents  unnoticed  phews  seconds"
    );
    for n in 0..house::house().nights.len() {
        for (name, _) in players {
            let these: Vec<_> = done.iter().filter(|d| d.name == name && d.n == n).collect();
            if these.is_empty() {
                continue;
            }
            let count = |test: &dyn Fn(&Played) -> bool| these.iter().filter(|d| test(d)).count();
            let mean = |f: &dyn Fn(&Played) -> f32| {
                these.iter().map(|d| f(d)).sum::<f32>() / these.len() as f32
            };
            let as_kid = |kid: u8| count(&|d| d.kid == kid && d.ending == Ending::Home);
            println!(
                "{:3} {name:7} {:3}/{:<3} {:4} {:5} {:4} {:9} {:3} {:5} {:8} {:9.1} {:9} {:7.1} {:8.0}",
                17 + n,
                count(&|d| d.ending == Ending::Home),
                these.len(),
                as_kid(0),
                as_kid(1),
                as_kid(2),
                count(&|d| d.ending == Ending::Mom),
                count(&|d| d.ending == Ending::Dad),
                count(&|d| d.ending == Ending::Santa),
                count(&|d| d.ending == Ending::Morning),
                mean(&|d| d.got),
                count(&|d| d.ending == Ending::Home && !d.noticed),
                mean(&|d| d.phews),
                mean(&|d| d.time)
            );
        }
    }
    if std::env::var("WHERE").is_ok() {
        for d in done.iter().filter(|d| d.ending != Ending::Home) {
            println!(
                "{} {} {} {}: {:?} after {:.0} s with {} at {:.1},{:.1}",
                d.name,
                17 + d.n,
                d.kid,
                d.seed,
                d.ending,
                d.time,
                d.got,
                d.at[0],
                d.at[1]
            );
        }
    }
}
