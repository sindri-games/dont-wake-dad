//! What a step of a night costs, and which script costs it:
//! cargo run --release --bin cost -- [seconds]

use std::collections::BTreeMap;
use std::time::Duration;

use house::{Bot, GOOD, Night, STEP};

fn main() {
    let seconds: f32 = std::env::args().nth(1).and_then(|n| n.parse().ok()).unwrap_or(20.0);
    let mut night = if std::env::var("KEYS").is_ok() { Night::begin(1) } else { Night::begin_by_touch(1) };
    let mut bot = Bot::new(GOOD, 3);
    night.run.session.set_measuring(true);
    let steps = (seconds / STEP) as u32;
    let mut scripts: BTreeMap<String, (Duration, u32)> = BTreeMap::new();
    let mut phases: BTreeMap<String, Duration> = BTreeMap::new();
    let mut slowest = Duration::ZERO;
    let mut whole = Duration::ZERO;
    let mut laid = Duration::ZERO;
    for _ in 0..steps {
        if !night.is("Night.live") {
            break;
        }
        bot.steer(&mut night);
        let report = night.report();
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
    println!("a step: {:.3} ms, the slowest {:.3} ms, laying out {:.3} ms", each(whole), slowest.as_secs_f64() * 1000.0, each(laid));
    for (name, time) in &phases {
        println!("  {name:14} {:.3} ms", each(*time));
    }
    let mut scripts: Vec<_> = scripts.into_iter().collect();
    scripts.sort_by_key(|s| std::cmp::Reverse(s.1.0));
    for (name, (time, runs)) in scripts {
        println!("  {name:14} {:.3} ms in {:.1} runs", each(time), f64::from(runs) / f64::from(steps));
    }
}
