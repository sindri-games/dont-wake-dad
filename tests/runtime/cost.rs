//! What a step of a night costs, and which script costs it:
//! cargo run --release --bin cost -- [seconds] [which day]

use std::collections::BTreeMap;
use std::time::Duration;

use house::{Bot, GOOD, Night, STEP};

fn main() {
    let seconds: f32 = std::env::args()
        .nth(1)
        .and_then(|n| n.parse().ok())
        .unwrap_or(20.0);
    let day: usize = std::env::args()
        .nth(2)
        .and_then(|n| n.parse().ok())
        .unwrap_or(18);
    let mut night = Night::begin(day - 17, 1);
    let mut bot = Bot::new(day - 17, GOOD, 3);
    night.run.session.set_measuring(true);
    let steps = (seconds / STEP) as u32;
    let mut scripts: BTreeMap<String, (Duration, u32)> = BTreeMap::new();
    let mut phases: BTreeMap<String, Duration> = BTreeMap::new();
    let mut slowest = Duration::ZERO;
    let mut whole = Duration::ZERO;
    let mut laid = Duration::ZERO;
    let (mut thought, mut stepped) = (Duration::ZERO, Duration::ZERO);
    for _ in 0..steps {
        if !night.is("Night.live") {
            break;
        }
        let started = std::time::Instant::now();
        bot.steer(&mut night);
        thought += started.elapsed();
        let started = std::time::Instant::now();
        let report = night.report();
        stepped += started.elapsed();
        for timing in &report.scripts.timings {
            let row = scripts.entry(timing.script.clone()).or_default();
            row.0 += timing.time;
            row.1 += timing.runs;
        }
        for phase in sindri_runtime::StepPhase::ALL {
            *phases.entry(format!("{phase:?}")).or_default() += report.times.phase(phase);
        }
        slowest = slowest.max(report.times.total());
        whole += report.times.total();
        let started = std::time::Instant::now();
        night.run.present().expect("it lays out");
        laid += started.elapsed();
    }
    let each = |d: Duration| d.as_secs_f64() * 1000.0 / f64::from(steps);
    println!(
        "a step: {:.3} ms, the slowest {:.3} ms, laying out {:.3} ms",
        each(whole),
        slowest.as_secs_f64() * 1000.0,
        each(laid)
    );
    println!(
        "around it: {:.3} ms, and the player's thinking {:.3} ms",
        each(stepped) - each(whole),
        each(thought)
    );
    for (name, time) in &phases {
        println!("  {name:14} {:.3} ms", each(*time));
    }
    let mut scripts: Vec<_> = scripts.into_iter().collect();
    scripts.sort_by_key(|s| std::cmp::Reverse(s.1.0));
    for (name, (time, runs)) in scripts {
        println!(
            "  {name:14} {:.3} ms in {:.1} runs",
            each(time),
            f64::from(runs) / f64::from(steps)
        );
    }
}
