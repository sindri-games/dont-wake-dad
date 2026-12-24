//! Many nights, by players of different skill, to see how hard they are:
//! cargo run --release --bin nights -- [nights each]

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

use house::{Bot, EXPERT, Ending, GOOD, NEW, Night};

/// One night told second by second, up to its end.
fn tell(name: &str, skill: house::Skill, kid: u8, seed: u64) {
    let mut night = Night::begin(kid);
    let mut bot = Bot::new(skill, seed);
    let mut lines = vec![];
    let mut next = 0.0;
    while night.is("Night.live") && night.time < 180.0 {
        bot.steer(&mut night);
        if night.time >= next {
            next += 0.5;
            let (g, [x, z]) = (|n: &str| night.get(n), night.child());
            lines.push(format!(
                "{:5.1}  me {x:4.1},{z:4.1} push {:+.1},{:+.1} for {:2} hid {}  mom {:4.1},{:4.1} looks {:4.0} mode {} to {:4.1},{:4.1} sure {:.2} sees {}  dad up {} wake {:.2} snores {} sure {:.2}  has {} at {} part {:.1} opened {}",
                night.time, bot.steer[0], bot.steer[1], bot.goal as i64, g("Night.hidden"), g("Mom.x"), g("Mom.z"), g("Mom.yaw"), g("Mom.mode"), g("Mom.to_x"), g("Mom.to_z"),
                g("Mom.sure"), g("Mom.sees"), g("Night.dad_up"), g("Night.wake"), g("Night.snoring"), g("Dad.sure"), g("Night.got"), g("Night.at"), g("Night.part"), bot.opened.iter().map(|o| if *o { '#' } else { '.' }).collect::<String>()
            ));
        }
        night.step();
    }
    println!("{name} {kid} {seed}: {:?}", night.ending());
    let last = std::env::var("LAST").ok().and_then(|n| n.parse().ok()).unwrap_or(24);
    for line in &lines[lines.len().saturating_sub(last)..] {
        println!("{line}");
    }
}

fn main() {
    if let Ok(which) = std::env::var("TELL") {
        // TELL="good 1 3": who, which child, which seed.
        let mut words = which.split_whitespace();
        let name = words.next().expect("a player").to_owned();
        let skill = match name.as_str() {
            "expert" => EXPERT,
            "good" => GOOD,
            _ => NEW,
        };
        let mut number = || words.next().and_then(|n| n.parse::<u64>().ok()).expect("a number");
        let (kid, seed) = (number() as u8, number());
        return tell(&name, skill, kid, seed);
    }
    let many: usize = std::env::args().nth(1).and_then(|n| n.parse().ok()).unwrap_or(8);
    let players = [("expert", EXPERT), ("good", GOOD), ("new", NEW)];
    let mut jobs = vec![];
    for (name, skill) in players {
        for kid in 0..3u8 {
            for seed in 0..many {
                jobs.push((name, skill, kid, seed as u64 + 1));
            }
        }
    }
    let next = AtomicUsize::new(0);
    let done = Mutex::new(vec![]);
    let started = std::time::Instant::now();
    std::thread::scope(|scope| {
        for _ in 0..std::thread::available_parallelism().map_or(4, |n| n.get()) {
            scope.spawn(|| {
                while let Some((name, skill, kid, seed)) = jobs.get(next.fetch_add(1, Ordering::Relaxed)).copied() {
                    let mut night = Night::begin(kid);
                    let ending = Bot::new(skill, seed).play(&mut night, 180.0);
                    let at = night.child();
                    done.lock().expect("no panic").push((name, kid, ending, night.get("Night.got"), night.get("Night.phews"), night.time, at));
                }
            });
        }
    });
    let done = done.into_inner().expect("no panic");
    let played: f32 = done.iter().map(|d| d.5).sum();
    println!("{} nights, {:.0} s of play in {:.0} s", done.len(), played, started.elapsed().as_secs_f32());
    for (name, _) in players {
        for (kid, who) in ["Agnes", "Amund", "Alma"].iter().enumerate() {
            let these: Vec<_> = done.iter().filter(|d| d.0 == name && usize::from(d.1) == kid).collect();
            let count = |e: Ending| these.iter().filter(|d| d.2 == e).count();
            let mean = |f: &dyn Fn(&(&str, u8, Ending, f32, f32, f32, [f32; 2])) -> f32| these.iter().map(|d| f(d)).sum::<f32>() / these.len() as f32;
            println!(
                "{name:7} {who:6} home {:2} of {:2}  mom {:2}  dad {:2}  morning {:2}   presents {:.1}  phews {:.1}  {:.0} s",
                count(Ending::Home), these.len(), count(Ending::Mom), count(Ending::Dad), count(Ending::Morning),
                mean(&|d| d.3), mean(&|d| d.4), mean(&|d| d.5)
            );
        }
    }
    if std::env::var("WHERE").is_ok() {
        for d in done.iter().filter(|d| d.2 != Ending::Home) {
            println!("{:7} {} {:?} after {:.0} s with {} at {:.1},{:.1}", d.0, d.1, d.2, d.5, d.3, d.6[0], d.6[1]);
        }
    }
}
