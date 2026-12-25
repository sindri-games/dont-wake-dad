//! Playing the game the way a person does, and reading back what happened.

use house::{Bot, EXPERT, Ending, GOOD, Night, house};
use sindri_platform::{GamepadButton, InputEvent, Key};

const MOM_CATCHES: f32 = 6.0;

/// Out of bed as Amund on the 18th: Dad asleep, Mom on her first round, and
/// nobody else about.
fn night() -> Night {
    Night::begin(1, 1)
}

/// Plays on until `done`, for at most `seconds`.
fn until(night: &mut Night, seconds: f32, done: impl Fn(&Night) -> bool) -> bool {
    let end = night.time + seconds;
    while night.time < end {
        if done(night) {
            return true;
        }
        night.step();
    }
    done(night)
}

#[test]
fn a_night_begins_in_the_children_s_room() {
    let night = night();
    let [x, z] = night.child();
    assert!(x < 5.0 && z < 4.5, "{x} {z}");
    assert_eq!(night.get("Night.got"), 0.0);
    assert!(!night.is("Dad.up") && night.is("Mom.up"));
}

#[test]
fn a_small_push_tiptoes_and_a_big_one_runs() {
    let mut night = night();
    night.put_child(6.0, 5.4);
    night.push(0.6, 0.0);
    night.play(0.5);
    let slow = night.get("Night.speed");
    night.put_child(6.0, 5.4);
    night.push(1.0, 0.0);
    night.play(0.5);
    let fast = night.get("Night.speed");
    assert!((1.0..1.3).contains(&slow), "tiptoe is {slow}");
    assert!((2.3..2.8).contains(&fast), "a run is {fast}");
}

#[test]
fn dad_sleeps_through_a_tiptoe_but_not_a_run() {
    let wakes = |push: f32| {
        let mut night = night();
        night.put_child(11.6, 6.0);
        let mut most = 0.0_f32;
        for turn in 0..8 {
            night.push(if turn % 2 == 0 { push } else { -push }, 0.0);
            night.play(0.45);
            most = most.max(night.get("Night.wake"));
        }
        most
    };
    assert_eq!(wakes(0.6), 0.0);
    assert!(wakes(1.0) > 0.3, "{}", wakes(1.0));
}

#[test]
fn a_snore_covers_a_noise() {
    // The same run, a little way off, while he snores and while he does not.
    let heard = |snoring: bool| {
        let mut night = night();
        night.put_child(12.9, 6.1);
        assert!(until(&mut night, 12.0, |n| n.is("Night.snoring") == snoring));
        assert!(until(&mut night, 12.0, |n| n.is("Night.snoring") != snoring));
        assert!(until(&mut night, 12.0, |n| n.is("Night.snoring") == snoring));
        night.put_child(12.9, 6.1);
        let mut most = 0.0_f32;
        for turn in 0..4 {
            night.push(if turn % 2 == 0 { 1.0 } else { -1.0 }, 0.0);
            night.play(0.5);
            most = most.max(night.get("Night.wake"));
        }
        most
    };
    assert_eq!(heard(true), 0.0);
    assert!(heard(false) > 0.0);
}

#[test]
fn mom_catches_whoever_stands_in_her_way() {
    let mut night = night();
    // The next few steps of her round lead here.
    let [x, z] = [night.get("Mom.goal_x"), night.get("Mom.goal_z")];
    night.put_child(x, z + 0.1);
    assert!(
        until(&mut night, MOM_CATCHES, |n| !n.is("Night.live")),
        "she walked past"
    );
    assert_eq!(night.ending(), Ending::Mom);
}

#[test]
fn she_walks_past_whoever_hides_and_it_is_a_near_miss() {
    let hide = house().hides[0];
    let mut night = night();
    night.put_child(hide[0], hide[1]);
    night.play(55.0);
    assert!(night.is("Night.live") && night.is("Night.hidden"));
    assert!(night.get("Night.phews") >= 1.0, "nobody said phew");
}

#[test]
fn every_hiding_place_hides_for_a_whole_round() {
    for (i, hide) in house().hides.iter().enumerate() {
        let mut night = night();
        night.put_child(hide[0], hide[1]);
        night.play(56.0);
        assert!(night.is("Night.live"), "found in hiding place {i}");
    }
}

#[test]
fn whoever_is_near_is_in_the_picture_or_marked_at_its_edge() {
    for size in [[412.0, 892.0], [892.0, 412.0], [1280.0, 720.0]] {
        let mut night = Night::begin_on(size, 0, 1, 1, 0).slowly();
        let side = size[0] / size[1];
        let mut edges = [0; 2];
        for hide in &house().hides {
            night.put_child(hide[0], hide[1]);
            night.play(1.5);
            for _ in 0..600 {
                night.step();
                let [x, z] = [night.get("Mom.x"), night.get("Mom.z")];
                let [right, up] = night.in_picture(x, z);
                let out = [right.abs() > side + 0.06, up.abs() > 1.2];
                let marked = night.shows("near-mom");
                let near = (x - hide[0]).hypot(z - hide[1]) < 8.9;
                if near && out.contains(&true) {
                    assert!(marked, "{size:?}: nothing says that she is at {right} {up}");
                }
                if marked {
                    let [mx, my, _] = night.place("near-mom");
                    assert!(mx.abs() < side && my.abs() < 1.0, "{size:?}: {mx} {my}");
                    // She is that way, and not to be seen well.
                    if out[0] {
                        assert!(mx * right > 0.0, "{size:?}: {mx} for {right}");
                    } else if out[1] {
                        assert!(my * up > 0.0, "{size:?}: {my} for {up}");
                    }
                    assert!(
                        right.abs() > side || up.abs() > 1.1,
                        "{size:?}: {right} {up}"
                    );
                    edges[usize::from(!out[0])] += 1;
                }
            }
        }
        assert!(night.is("Night.live"));
        // Upright she comes from the sides, and otherwise from below as well.
        assert!(edges[usize::from(side > 1.0)] > 50, "{size:?}: {edges:?}");
    }
}

#[test]
fn on_the_first_evening_there_is_a_mark_for_the_tree_and_then_for_the_bed() {
    let mut night = Night::begin(0, 1);
    let marks = |n: &Night| [n.shows("near-tree"), n.shows("near-bed")];
    night.play(1.0);
    assert_eq!(marks(&night), [true, false]);
    assert!(night.place("near-tree")[0] > 0.0, "it is to the right");
    night.put_child(12.6, 6.0);
    night.play(2.0);
    assert_eq!(marks(&night), [false, false], "the tree is there to see");
    let need = night.tonight().need as f32;
    night.set("Night.got", need);
    night.play(0.2);
    assert_eq!(marks(&night), [false, true]);
    assert!(night.place("near-bed")[0] < 0.0, "it is to the left");
    // Nobody has to be shown the way twice.
    let mut night = Night::begin(1, 1);
    night.play(1.0);
    assert_eq!(marks(&night), [false, false]);
}

#[test]
fn hiding_in_plain_sight_fools_nobody() {
    let hide = house().hides[0];
    let mut night = night();
    // Wait under the kitchen table until she is near, then come out and dive
    // back under while she looks.
    night.put_child(hide[0], hide[1]);
    let near = |n: &Night| (n.get("Mom.x") - hide[0]).hypot(n.get("Mom.z") - hide[1]) < 2.6;
    assert!(
        until(&mut night, 60.0, |n| n.time > 12.0 && near(n)),
        "she never comes"
    );
    let [mx, mz] = [night.get("Mom.x"), night.get("Mom.z")];
    let yaw = night.get("Mom.yaw").to_radians();
    night.put_child(mx + yaw.cos() * 1.3, mz - yaw.sin() * 1.3);
    assert!(
        until(&mut night, 0.5, |n| n.is("Mom.sees")),
        "she does not see"
    );
    night.put_child(hide[0], hide[1]);
    let found = until(&mut night, MOM_CATCHES, |n| !n.is("Night.live"));
    assert!(
        found || night.get("Mom.mode") >= 4.0,
        "she lost interest at once"
    );
}

#[test]
fn a_present_is_shaken_open_and_waits_if_interrupted() {
    let mut night = night();
    let treat = night.tonight().treats[2];
    night.put_child(treat[0], treat[1] + 0.5);
    night.play(1.0);
    let part = night.get("Night.part");
    assert!((0.3..0.8).contains(&part), "{part}");
    // Off, and back again.
    night.put_child(treat[0], treat[1] + 1.8);
    night.push(0.0, 0.3);
    night.play(0.2);
    night.push(0.0, 0.0);
    night.put_child(treat[0], treat[1] + 0.5);
    night.play(0.3);
    assert!(
        night.get("Night.part") >= part,
        "it had to be started again"
    );
    assert!(until(&mut night, 2.0, |n| n.get("Night.got") == 1.0));
}

#[test]
fn home_needs_enough_presents() {
    for (short, home) in [(1.0, false), (0.0, true)] {
        let mut night = night();
        let got = night.tonight().need as f32 - short;
        // Out, so that there is something to come home from.
        night.put_child(3.7, 5.2);
        night.play(0.1);
        night.set("Night.got", got);
        night.put_child(2.5, 2.6);
        night.play(0.5);
        assert_eq!(night.ending() == Ending::Home, home, "with {got}");
    }
}

#[test]
fn dad_gets_up_looks_about_and_goes_back_to_sleep() {
    let mut night = night();
    // Under the kitchen table, where neither of them finds anybody.
    let hide = house().hides[0];
    assert!(until(&mut night, 12.0, |n| n.is("Night.snoring")));
    assert!(until(&mut night, 12.0, |n| !n.is("Night.snoring")));
    night.put_child(12.5, 6.0);
    night.set("Night.wake", 0.97);
    night.push(1.0, 0.0);
    assert!(
        until(&mut night, 2.0, |n| n.is("Dad.up")),
        "he slept through it"
    );
    night.push(0.0, 0.0);
    night.put_child(hide[0], hide[1]);
    assert!(
        until(&mut night, 30.0, |n| !n.is("Dad.up")),
        "he never sat down again"
    );
    assert!(night.is("Night.live"));
    let dad = [night.get("Dad.x"), night.get("Dad.z")];
    assert!(
        (dad[0] - 11.85).abs() < 0.2 && (dad[1] - 4.9).abs() < 0.2,
        "{dad:?}"
    );
}

#[test]
fn nothing_moves_while_it_is_paused() {
    let mut night = night();
    night.play(1.0);
    night.press(Key::P);
    let before = [night.get("Mom.x"), night.get("Mom.z"), night.get("Night.x")];
    night.push(1.0, 0.0);
    night.play(2.0);
    assert_eq!(
        before,
        [night.get("Mom.x"), night.get("Mom.z"), night.get("Night.x")]
    );
    night.press(Key::P);
    night.play(0.5);
    assert_ne!(before[2], night.get("Night.x"));
}

#[test]
fn a_controller_is_all_it_takes() {
    let mut night = Night::open([1280.0, 720.0]);
    // Alma, by the stick; from there round to Agnes, and back.
    night.push(1.0, 0.0);
    night.play(0.5);
    assert_eq!(night.get("Night.kid"), 2.0, "once, however long it is held");
    night.push(0.0, 0.0);
    night.press_pad(GamepadButton::DPadRight);
    assert_eq!(night.get("Night.kid"), 0.0);
    night.press_pad(GamepadButton::DPadLeft);
    assert_eq!(night.get("Night.kid"), 2.0);
    // Three doors are open: the calendar, and one door back in it.
    night.set("Won.doors", 3.0);
    night.set("Night.n", 2.0);
    night.press_pad(GamepadButton::South);
    assert!(night.shows("screen-calendar"));
    night.play(0.3);
    night.push(0.0, 1.0);
    night.play(0.3);
    night.push(0.0, 0.0);
    assert_eq!(night.get("Night.n"), 1.0);
    night.press_pad(GamepadButton::South);
    assert!(night.shows("screen-opening"));
    night.play(0.6);
    night.press_pad(GamepadButton::South);
    assert!(night.is("Night.live"));
    night.press_pad(GamepadButton::Start);
    assert!(night.is("Night.paused"));
    night.press_pad(GamepadButton::East);
    assert!(night.is("Night.live") && !night.is("Night.paused"));
    let [x, _] = night.child();
    night.push(-0.6, 0.0);
    night.play(0.5);
    assert!(night.child()[0] < x - 0.3);
}

#[test]
fn after_being_caught_the_next_night_starts_afresh() {
    let mut night = night();
    night.set("Night.got", 2.0);
    night.put_child(night.get("Mom.goal_x"), night.get("Mom.goal_z") + 0.1);
    assert!(until(&mut night, MOM_CATCHES, |n| !n.is("Night.live")));
    night.play(6.0);
    night.press(Key::Enter);
    night.play(4.0);
    assert!(night.is("Night.live"), "no new night");
    assert_eq!(night.get("Night.got"), 0.0);
    let [x, z] = night.child();
    assert!(x < 5.0 && z < 4.5, "{x} {z}");
}

#[test]
fn whoever_is_caught_is_carried_back_and_stood_over() {
    let mut night = night();
    night.put_child(night.get("Mom.goal_x"), night.get("Mom.goal_z") + 0.1);
    assert!(until(&mut night, MOM_CATCHES, |n| !n.is("Night.live")));
    assert!(
        until(&mut night, 4.0, |n| n.is("Night.carried")),
        "she left them there"
    );
    let from = night.child();
    night.play(1.5);
    let to = night.child();
    assert!(
        (from[0] - to[0]).hypot(from[1] - to[1]) > 1.0,
        "{from:?} to {to:?}"
    );
    night.play(3.0);
    // Beside Amund's bed.
    let mom = [night.get("Mom.x"), night.get("Mom.z")];
    assert!(
        !night.is("Night.carried") && (mom[0] - 2.5).abs() < 1.2 && mom[1] < 2.6,
        "{mom:?}"
    );
}

#[test]
fn whoever_walks_never_stops_for_long_and_comes_round_again() {
    for (n, tonight) in house().nights.iter().enumerate() {
        for (who, round) in house::WALKERS.iter().zip(&tonight.rounds) {
            if round.stops.is_empty() {
                continue;
            }
            let mut night = Night::begin(n, 1).slowly();
            let (mut last, mut still, mut longest) = ([0.0; 2], 0.0_f32, 0.0_f32);
            let mut stops = [false; 64];
            while night.time < 75.0 {
                // The child is in bed, as far as anybody can tell.
                night.put_child(2.5, 2.7);
                night.step();
                let at = [
                    night.get(&format!("{who}.x")),
                    night.get(&format!("{who}.z")),
                ];
                still = if at == last { still + night.dt } else { 0.0 };
                longest = longest.max(still);
                last = at;
                stops[night.get(&format!("{who}.stop")) as usize] = true;
            }
            // It takes Dad a while to get over the fuse box.
            let most = if tonight.dark { 5.2 } else { 4.0 };
            assert!(longest < most, "night {n}: {who} stood for {longest} s");
            let seen = stops.iter().filter(|s| **s).count();
            assert_eq!(
                seen,
                round.stops.len(),
                "night {n}: {who} skipped a part of the round"
            );
        }
    }
}

#[test]
fn a_night_won_opens_the_next_door() {
    let mut night = Night::begin(0, 1);
    assert_eq!(night.get("Won.doors"), 1.0);
    night.put_child(3.7, 5.2);
    night.play(0.1);
    night.set("Night.got", night.tonight().many() as f32);
    night.put_child(2.5, 2.6);
    night.play(3.0);
    // Home, with every present, and nobody noticed.
    assert_eq!(
        (
            night.ending(),
            night.get("Won.stars"),
            night.get("Won.doors")
        ),
        (Ending::Home, 7.0, 2.0)
    );
    night.press(Key::Enter);
    night.play(4.0);
    assert!(night.is("Night.live"));
    assert_eq!(night.get("Night.n"), 1.0);
}

#[test]
fn whoever_was_up_the_night_before_is_back_in_bed() {
    let mut night = Night::begin(1, 1);
    night.set("Won.doors", 8.0);
    night.play(4.0);
    night.press(Key::Escape);
    night.tap("pause-out");
    night.play(0.5);
    night.press(Key::Enter);
    night.set("Night.n", 0.0);
    night.play(0.2);
    night.press(Key::Enter);
    night.play(5.0);
    assert!(night.is("Night.live") && !night.is("Mom.up"));
    // On her pillow, that is: the neck by the edge of it, inside the house.
    let [x, y, z] = night.place("mom-head-sleep");
    assert!(
        (1.0..3.0).contains(&x) && (0.4..0.9).contains(&y) && (9.7..10.4).contains(&z),
        "Mom's neck is at {x} {y} {z}"
    );
}

/// Whoever has had to carry a child back twice is tired, and with their eyes
/// shut they see nothing, not even somebody right in front of them.
#[test]
fn tired_parents_yawn_and_see_nothing() {
    assert_eq!(Night::begin_after(1, 1, 1, 0).get("Night.tired"), 0.0);
    let mut night = Night::begin_after(3, 1, 1, 0);
    assert_eq!(night.get("Night.tired"), 1.0);
    let mut waited = 0;
    while night.shows("mom-sight") {
        night.step();
        waited += 1;
        assert!(waited < 60 * 12, "nobody yawns");
    }
    let (x, z, yaw) = (
        night.get("Mom.x"),
        night.get("Mom.z"),
        night.get("Mom.yaw").to_radians(),
    );
    let nose = |night: &mut Night| night.put_child(x + 1.3 * yaw.cos(), z - 1.3 * yaw.sin());
    for _ in 0..75 {
        nose(&mut night);
        night.step();
        assert_eq!(night.get("Mom.sure"), 0.0, "she sees with her eyes shut");
    }
    for _ in 0..75 {
        nose(&mut night);
        night.step();
    }
    assert!(
        night.get("Mom.sure") > 0.2 || !night.is("Night.live"),
        "and with them open she does not"
    );
}

/// Caught, caught and caught again: from the second time on they get tired, and
/// a night that went well is the end of it.
#[test]
fn being_caught_again_and_again_makes_it_easier() {
    let mut night = Night::begin(1, 1);
    for tired in [0.0, 0.0, 0.5, 1.0, 1.5, 1.6] {
        assert!((night.get("Night.tired") - tired).abs() < 1e-4);
        let mut waited = 0;
        while night.is("Night.live") {
            let yaw = night.get("Mom.yaw").to_radians();
            night.put_child(
                night.get("Mom.x") + yaw.cos(),
                night.get("Mom.z") - yaw.sin(),
            );
            night.step();
            waited += 1;
            assert!(waited < 60 * 20, "she never catches anybody");
        }
        night.play(6.5);
        night.press(Key::Enter);
        night.play(0.5);
        night.press(Key::Enter);
        night.play(0.2);
        assert!(night.is("Night.live"), "out again");
    }
    win(&mut night);
    assert_eq!(night.get("Night.fails"), 0.0);
}

/// Everything, unnoticed, in no time at all.
fn win(night: &mut Night) {
    night.put_child(3.7, 5.2);
    night.play(0.1);
    night.set("Night.got", 7.0);
    night.set("Night.noticed", 0.0);
    night.put_child(0.9 + night.get("Night.kid") * 1.6, 2.6);
    night.play(4.4);
    assert_eq!(
        (night.ending(), night.get("Won.stars")),
        (Ending::Home, 7.0)
    );
}

fn hat_on(night: &Night, who: &str) -> usize {
    let on: Vec<_> = (1..6)
        .filter(|i| night.shows(&format!("{who}-hat-{i}")))
        .collect();
    assert!(on.len() < 2, "{on:?} on top of each other");
    on.first().copied().unwrap_or(0)
}

#[test]
fn stars_are_worth_a_hat() {
    let worth = |stars: usize| [5, 10, 15, 20, 24].iter().filter(|&&s| stars >= s).count();
    let mut night = Night::open([412.0, 892.0]);
    night.press(Key::H);
    assert_eq!(hat_on(&night, "amund"), 0, "a hat for nothing");
    night.press(Key::ArrowLeft);
    night.press(Key::Enter);
    night.play(0.5);
    for n in 0..8 {
        night.press(Key::Enter);
        night.play(0.4);
        assert_eq!(night.get("Night.n"), n as f32);
        // Out of bed, and in the picture.
        night.press(Key::Enter);
        night.play(2.0);
        // Whatever she had so far, she has on.
        let (had, have) = (worth(3 * n), worth(3 * n + 3));
        assert_eq!(hat_on(&night, "agnes"), had);
        assert_eq!(night.shows("agnes-knot"), [0, 2, 5].contains(&had));
        win(&mut night);
        // A new one lies on the bed, and an old one does not. Nobody sleeps in it.
        for i in 1..6 {
            assert_eq!(
                night.shows(&format!("prize-{i}")),
                i == have && have > had,
                "hat {i} on night {n}"
            );
        }
        assert_eq!(hat_on(&night, "agnes"), 0);
        if n < 7 {
            night.press(Key::Enter);
            night.play(0.5);
        }
    }
    // They can be changed for one another, by each child for itself.
    night.press(Key::Escape);
    night.play(0.3);
    night.press(Key::Escape);
    night.play(0.3);
    assert!(!night.shows("prize-5"));
    for hat in [5, 0, 1, 2, 3, 4, 5, 0, 1] {
        assert_eq!(hat_on(&night, "agnes"), hat);
        night.press(Key::H);
    }
    night.press(Key::ArrowRight);
    night.press(Key::H);
    assert_eq!(
        (
            hat_on(&night, "agnes"),
            hat_on(&night, "amund"),
            hat_on(&night, "alma")
        ),
        (2, 1, 0)
    );
}

/// The 20th, with Mom out of the way and Dustin right beside whoever is up.
fn beside_dustin(x: f32, z: f32) -> Night {
    let mut night = Night::begin(3, 1);
    night.put_child(x, z);
    night.set("Dustin.x", x + 0.9);
    night.set("Dustin.z", z);
    night.play(0.1);
    night
}

#[test]
fn whoever_walks_onto_dustin_rides_him_until_they_let_go() {
    let mut night = beside_dustin(2.0, 5.5);
    night.run.key(Key::ArrowRight, true);
    assert!(
        until(&mut night, 2.0, |n| n.is("Night.riding")),
        "nobody got on"
    );
    let from = night.child()[0];
    // Over a board that creaks for everybody else, and not a sound.
    night.play(1.6);
    assert!(
        night.child()[0] > from + 1.5,
        "he hardly moves: {}",
        night.child()[0] - from
    );
    night.run.key(Key::ArrowRight, false);
    night.play(0.8);
    assert!(!night.is("Night.riding"), "nobody got off");
    assert!(!night.is("Night.noticed"));
}

#[test]
fn dustin_complains_about_whoever_is_in_his_way() {
    // Right by the armchair, where everybody can hear what he says.
    let mut night = beside_dustin(12.0, 6.1);
    assert_eq!(night.get("Night.wake"), 0.0);
    night.set("Dustin.x", 12.3);
    night.play(0.3);
    assert!(night.get("Night.wake") > 0.0, "he said nothing");
}

/// The 21st, with a child in front of the sofa, or wherever.
fn before_grandma(x: f32, z: f32, awake: bool) -> Night {
    let mut night = Night::begin(4, 1);
    night.put_child(x, z);
    // Nobody is in the living room until she looks straight ahead, or not at all.
    let there = |n: &Night| {
        n.is("Nan.awake") == awake
            && n.get("Nan.left") > 2.5
            && (!awake || (n.get("Nan.yaw") - 80.0).abs() < 12.0)
    };
    while !there(&night) {
        night.put_child(2.5, 2.7);
        night.step();
    }
    night.put_child(x, z);
    night
}

#[test]
fn grandma_calls_out_to_whoever_she_sees_and_everybody_hears_it() {
    let mut night = before_grandma(13.1, 5.7, true);
    assert!(
        until(&mut night, 3.0, |n| n.get("Nan.sure") >= 1.0),
        "she sees nobody"
    );
    assert_eq!(night.get("Night.wake"), 0.0);
    night.put_child(14.4, 8.9);
    assert!(
        until(&mut night, 3.0, |n| n.get("Night.wake") > 0.0),
        "Dad heard nothing"
    );
    assert!(
        until(&mut night, 1.0, |n| n.get("Mom.mode") >= 4.0),
        "Mom heard nothing"
    );
    assert!(night.is("Night.live") && night.is("Night.noticed"));
}

#[test]
fn grandma_hears_nothing_and_sleeps_in_between() {
    // Up and down behind her back, as loud as can be.
    let mut night = before_grandma(11.0, 9.6, true);
    for turn in 0..6 {
        night.push(if turn % 2 == 0 { 1.0 } else { -1.0 }, 0.0);
        night.play(0.6);
        assert_eq!(night.get("Nan.sure"), 0.0);
    }
    // Right in front of her, while she sleeps.
    let mut night = before_grandma(12.6, 6.0, false);
    night.play(2.0);
    assert_eq!(night.get("Nan.sure"), 0.0);
}

#[test]
fn whoever_rides_dustin_is_dustin_as_far_as_grandma_can_tell() {
    let mut night = before_grandma(12.9, 6.0, true);
    night.set("Night.riding", 1.0);
    night.set("Dustin.x", 12.9);
    night.set("Dustin.z", 6.0);
    night.push(0.0, -0.6);
    night.play(1.0);
    assert!(night.is("Night.riding"));
    assert_eq!(night.get("Nan.sure"), 0.0);
}

#[test]
fn a_rabbit_tells_mom_about_every_noise_near_it_but_a_tiptoe() {
    let mut night = Night::begin(5, 1);
    night.put_child(1.0, 5.7);
    for push in [0.6, -0.6, 0.6, -0.6] {
        night.push(push, 0.0);
        night.play(0.4);
    }
    assert!(!night.is("Night.noticed"), "it heard a tiptoe");
    night.push(1.0, 0.0);
    assert!(
        until(&mut night, 1.0, |n| n.is("Night.noticed")),
        "it heard nothing"
    );
    assert!(
        until(&mut night, 0.3, |n| n.get("Mom.mode") >= 4.0),
        "nobody told Mom"
    );
    // And she comes all the way.
    night.push(0.0, 0.0);
    night.put_child(2.5, 2.7);
    assert!(
        until(&mut night, 12.0, |n| (n.get("Mom.x") - 2.4)
            .hypot(n.get("Mom.z") - 4.85)
            < 1.2),
        "she did not come"
    );
}

#[test]
fn a_rabbit_is_switched_off_until_mom_finds_it() {
    let mut night = Night::begin(5, 1);
    night.put_child(2.2, 5.4);
    assert!(
        until(&mut night, 1.6, |n| !n.is("Rabbits.on_0")),
        "it is still on"
    );
    night.push(-1.0, 0.0);
    night.play(0.5);
    // Out of the run, before they are anywhere else.
    night.push(0.0, 0.0);
    night.play(0.3);
    assert!(!night.is("Night.noticed"));
    // The one by the tree, which she walks past.
    night.put_child(12.0, 1.8);
    assert!(
        until(&mut night, 1.6, |n| !n.is("Rabbits.on_1")),
        "it is still on"
    );
    night.put_child(2.5, 2.7);
    assert!(
        until(&mut night, 60.0, |n| n.is("Rabbits.on_1")),
        "she never found it"
    );
    assert!(!night.is("Rabbits.on_0"));
    assert!(!night.is("Night.noticed"));
}

/// The 23rd, with Amund out of everybody's way and Dad just at the fuse box.
fn by_the_fuse() -> Night {
    let mut night = Night::begin(6, 1);
    night.play(0.3);
    assert!(!night.is("Power.on"), "the lights are still on");
    assert!(
        until(&mut night, 45.0, |n| n.is("Power.trying")),
        "he never finds the fuse"
    );
    night
}

#[test]
fn dad_finds_the_fuse_and_everything_is_lit_up_for_a_moment() {
    let mut night = by_the_fuse();
    // Where the lamp in the hall would shine, if it did.
    night.put_child(5.6, 5.55);
    night.play(0.2);
    assert!(!night.is("Night.lit") && night.get("Power.soon") > 0.85);
    assert!(
        until(&mut night, 2.5, |n| n.is("Power.blaze")),
        "nothing comes of it"
    );
    night.play(0.1);
    assert!(night.is("Night.lit"));
    assert!(
        until(&mut night, 2.0, |n| !n.is("Power.blaze")),
        "it stays on"
    );
    night.play(0.1);
    assert!(!night.is("Night.lit") && !night.is("Power.on") && night.get("Power.soon") < 0.2);
}

#[test]
fn with_the_lights_on_he_sees_right_across_the_room() {
    let mut night = by_the_fuse();
    // Seven metres off, which is further than a torch shows him anything.
    night.put_child(14.1, 7.6);
    night.play(1.5);
    assert_eq!(night.get("Dad.sure"), 0.0);
    assert!(
        until(&mut night, 2.4, |n| n.get("Dad.sure") > 0.2),
        "he sees nothing"
    );
}

#[test]
fn a_noise_takes_him_away_from_the_fuse() {
    let mut night = by_the_fuse();
    // Over the duck in the kitchen, and away.
    night.put_child(9.0, 2.1);
    night.push(1.0, 0.0);
    night.play(0.35);
    night.push(0.0, 0.0);
    night.put_child(2.5, 2.7);
    assert!(!night.is("Power.trying"), "he heard nothing");
    assert!(
        !until(&mut night, 4.0, |n| n.is("Power.blaze")),
        "the lights come on by themselves"
    );
}

/// The 24th, with Amund in bed as far as anybody can tell.
fn christmas_eve() -> Night {
    let mut night = Night::begin(7, 1);
    night.play(0.3);
    assert!(
        night.is("Santa.up") && night.is("Night.giving"),
        "it is not Christmas"
    );
    night
}

/// Whether nobody who walks about is anywhere near.
fn alone(night: &Night, [x, z]: [f32; 2]) -> bool {
    let far =
        |who: &str| (night.get(&format!("{who}.x")) - x).hypot(night.get(&format!("{who}.z")) - z);
    house::WALKERS
        .iter()
        .all(|who| !night.is(&format!("{who}.up")) || far(who) > 4.0)
}

/// Picks up as many of the presents as asked, wherever they are, and goes back
/// to bed with them.
fn fetch(night: &mut Night, many: usize) {
    let treats = &night.tonight().treats;
    for [x, z] in treats.iter().filter(|t| t[0] >= 0.0).take(many) {
        let load = night.get("Night.load");
        assert!(
            until(night, 60.0, |n| alone(n, [*x, *z])),
            "somebody is always there"
        );
        night.put_child(*x, *z);
        assert!(
            until(night, 1.6, |n| n.get("Night.load") > load),
            "it stays where it is"
        );
        night.put_child(2.5, 3.6);
        night.play(0.1);
    }
}

/// Puts down what they carry, as soon as Santa is out of the way.
fn give(night: &mut Night) {
    let [x, z, _] = house().give;
    assert!(
        until(night, 60.0, |n| alone(n, [x, z])),
        "somebody is always there"
    );
    night.put_child(x, z + 0.8);
    assert!(
        until(night, 3.0, |n| n.get("Night.load") == 0.0),
        "nothing is put down"
    );
    night.put_child(2.5, 2.6);
    night.play(0.2);
}

/// Somewhere to stand so far from Santa, with nothing in between, and as much
/// behind him as there is room for.
fn behind_santa(night: &Night, far: f32) -> [f32; 2] {
    let (at, yaw) = (
        [night.get("Santa.x"), night.get("Santa.z")],
        night.get("Santa.yaw"),
    );
    let round =
        [180.0, 150.0, 210.0, 120.0, 240.0, 90.0, 270.0_f32].map(|a| (yaw + a).to_radians());
    let spots = round.map(|a| [at[0] + a.cos() * far, at[1] - a.sin() * far]);
    let indoors = |p: &[f32; 2]| p[0] > 0.5 && p[0] < 14.5 && p[1] > 0.5 && p[1] < 10.5;
    let free = |p: &[f32; 2]| indoors(p) && house().in_view(at, *p) && !house().is_solid(*p, 0.4);
    spots.into_iter().find(free).expect("room behind him")
}

#[test]
fn santa_hears_nothing_and_sees_all_round_him() {
    let mut night = christmas_eve();
    // Running on the spot behind him, just out of the light of his lantern.
    night.push(0.0, 1.0);
    for _ in 0..90 {
        let [x, z] = behind_santa(&night, 3.0);
        night.put_child(x, z);
        night.step();
        assert!(night.get("Night.speed") > 1.4, "nobody runs");
        assert!(
            night.get("Santa.sure") == 0.0 && night.get("Santa.mode") < 4.0,
            "he noticed"
        );
    }
    // And in the light of it, behind his back all the same.
    night.push(0.0, 0.0);
    let [x, z] = behind_santa(&night, 1.6);
    night.put_child(x, z);
    assert!(
        until(&mut night, 1.0, |n| n.get("Santa.sure") > 0.2),
        "he sees nothing"
    );
}

#[test]
fn whoever_santa_catches_goes_back_to_bed_as_well() {
    let mut night = christmas_eve();
    let caught = |n: &Night| !n.is("Night.live");
    while !caught(&night) && night.time < 12.0 {
        night.put_child(night.get("Santa.x"), night.get("Santa.z") + 0.9);
        night.step();
    }
    assert_eq!(night.ending(), Ending::Santa);
    assert!(
        until(&mut night, 4.0, |n| n.is("Night.carried")),
        "he left them there"
    );
    night.play(3.0);
    night.press(Key::Enter);
    night.play(1.0);
    let santa = [night.get("Santa.x"), night.get("Santa.z")];
    assert!((santa[0] - 2.5).abs() < 1.2 && santa[1] < 2.6, "{santa:?}");
}

#[test]
fn only_what_is_under_the_tree_has_been_given() {
    let mut night = christmas_eve();
    let need = night.tonight().need;
    fetch(&mut night, need);
    assert_eq!(
        (night.get("Night.load"), night.get("Night.got")),
        (need as f32, 0.0)
    );
    night.put_child(2.5, 2.6);
    night.play(0.5);
    assert!(night.is("Night.live"), "all of it is still in their arms");
    give(&mut night);
    assert_eq!(
        (night.get("Night.got"), night.ending()),
        (need as f32, Ending::Home)
    );
}

#[test]
fn a_big_pile_rustles_and_a_small_one_does_not() {
    // On tiptoe on bare boards, half a metre in front of Dad.
    let wakes = |many: usize| {
        let mut night = christmas_eve();
        fetch(&mut night, many);
        night.set("Night.wake", 0.0);
        night.put_child(12.9, 5.0);
        let mut most = 0.0_f32;
        for turn in 0..8 {
            night.push(0.0, if turn % 2 == 0 { 0.6 } else { -0.6 });
            night.play(0.45);
            most = most.max(night.get("Night.wake"));
        }
        most
    };
    assert_eq!(wakes(2), 0.0);
    assert!(wakes(5) > 0.0, "he hears nothing");
}

#[test]
fn whoever_is_caught_with_presents_starts_again_without() {
    let mut night = christmas_eve();
    fetch(&mut night, 2);
    let [x, z] = [night.get("Mom.goal_x"), night.get("Mom.goal_z")];
    night.put_child(x, z + 0.1);
    assert!(
        until(&mut night, MOM_CATCHES, |n| !n.is("Night.live")),
        "she walked past"
    );
    night.play(6.0);
    night.press(Key::Enter);
    night.play(6.5);
    assert!(night.is("Night.live"), "no new night");
    assert_eq!(
        (
            night.get("Night.load"),
            night.get("Night.got"),
            night.get("Night.taken")
        ),
        (0.0, 0.0, 0.0)
    );
}

#[test]
fn after_christmas_eve_comes_the_morning() {
    let mut night = christmas_eve();
    // By then every door is open.
    night.set("Won.doors", 8.0);
    fetch(&mut night, 3);
    give(&mut night);
    assert_eq!(
        (night.ending(), night.get("Night.got")),
        (Ending::Home, 3.0)
    );
    night.play(4.5);
    night.press(Key::Enter);
    night.play(0.5);
    assert!(
        night.is("Morning.on") && !night.is("Morning.done"),
        "nobody wakes up"
    );
    // Everybody looks at what they got, and that is that.
    assert!(
        until(&mut night, 40.0, |n| n.is("Morning.done")),
        "it goes on for ever"
    );
    night.play(1.0);
    night.press(Key::Enter);
    night.play(0.5);
    assert!(!night.is("Morning.on"));
    // Back at the calendar, from where any night can be had again.
    assert_eq!(night.get("Night.n"), 7.0);
    night.press(Key::ArrowLeft);
    night.press(Key::Enter);
    night.play(6.5);
    assert!(night.is("Night.live") && !night.is("Santa.up"));
    assert_eq!(night.get("Night.n"), 6.0);
}

// --- Agnes, Amund and Alma ----------------------------------------------------------

/// Puts the child right in Mom's way, and waits for her to be sure of it.
fn walk_into_mom(night: &mut Night) {
    let [x, z] = [night.get("Mom.goal_x"), night.get("Mom.goal_z")];
    night.put_child(x, z + 0.1);
}

#[test]
fn agnes_is_let_off_once_and_only_once() {
    let mut night = Night::begin(1, 0);
    walk_into_mom(&mut night);
    assert!(
        until(&mut night, MOM_CATCHES, |n| n.get("Night.pleading") > 0.0),
        "she walked past"
    );
    assert!(
        until(&mut night, 9.0, |n| n.get("Night.pleading") == 0.0),
        "it goes on for ever"
    );
    assert!(night.is("Night.live") && night.is("Night.excused"));
    // For a moment nobody minds her, not even right in front of them.
    while night.get("Night.spared") > 0.1 {
        let yaw = night.get("Mom.yaw").to_radians();
        night.put_child(
            night.get("Mom.x") + yaw.cos() * 0.7,
            night.get("Mom.z") - yaw.sin() * 0.7,
        );
        night.step();
        assert_eq!(night.get("Mom.sure"), 0.0, "she looks after all");
    }
    assert!(
        until(&mut night, MOM_CATCHES, |n| !n.is("Night.live")),
        "she got away with it twice"
    );
    assert_eq!(night.ending(), Ending::Mom);
}

#[test]
fn santa_has_heard_it_before() {
    let mut night = Night::begin(7, 0);
    while night.is("Night.live") && night.time < 12.0 {
        night.put_child(night.get("Santa.x"), night.get("Santa.z") + 0.9);
        night.step();
    }
    assert_eq!(night.ending(), Ending::Santa);
    assert!(!night.is("Night.excused"));
}

/// Somewhere in front of Mom where a child fits and a grown-up does not.
fn tight_spot(night: &Night) -> Option<[f32; 2]> {
    let (at, yaw) = (
        [night.get("Mom.x"), night.get("Mom.z")],
        night.get("Mom.yaw"),
    );
    let turns = (-20..=20).step_by(4).map(|a| (yaw + a as f32).to_radians());
    let spots = turns.flat_map(|a| (12..38).step_by(2).map(move |d| (a, d as f32 * 0.1)));
    let spots = spots.map(|(a, d)| [at[0] + a.cos() * d, at[1] - a.sin() * d]);
    let tight = |p: &[f32; 2]| {
        !house().is_solid(*p, 0.2) && house().is_solid(*p, 0.26) && house().in_view(at, *p)
    };
    spots.into_iter().find(|p| {
        tight(p)
            && !house()
                .hides
                .iter()
                .any(|h| (h[0] - p[0]).hypot(h[1] - p[1]) < h[2])
    })
}

#[test]
fn whoever_is_caught_in_a_corner_is_reached_there() {
    let mut places = 0;
    for kid in [0, 1] {
        for later in 0..5 {
            let mut night = Night::begin(1, kid);
            night.play(later as f32 * 7.0);
            assert!(until(&mut night, 30.0, |n| n.get("Mom.mode") == 2.0
                && tight_spot(n).is_some()));
            let [x, z] = tight_spot(&night).expect("a corner");
            night.put_child(x, z);
            let caught = |n: &Night| !n.is("Night.live") || n.is("Night.excused");
            if !until(&mut night, 5.0, caught) {
                continue;
            }
            places += 1;
            let over = |n: &Night| {
                if kid == 0 {
                    n.get("Night.pleading") == 0.0
                } else {
                    n.is("Night.carried")
                }
            };
            assert!(until(&mut night, 9.0, over), "nobody gets to {x} {z}");
        }
    }
    assert!(places >= 6, "only {places} were caught");
}

/// Beside one of tonight's ducks, with the way ahead of it clear.
fn beside_a_duck(kid: u8, push: f32) -> Night {
    let mut night = Night::begin(1, kid);
    let ducks = night.tonight().ducks.iter();
    let clear = |d: &&[f32; 2]| {
        d[0] > 0.0 && (0..14).all(|i| !house().is_solid([d[0] - 1.0 + i as f32 * 0.1, d[1]], 0.2))
    };
    let [x, z] = *ducks.clone().find(clear).expect("a duck");
    assert!(
        until(&mut night, 60.0, |n| alone(n, [x, z])),
        "somebody is always there"
    );
    night.put_child(x - 1.0, z);
    night.push(push, 0.0);
    assert!(
        until(&mut night, 3.0, |n| n.child()[0] > x),
        "nobody gets there"
    );
    night.push(0.0, 0.0);
    night.play(0.3);
    night
}

#[test]
fn amund_picks_up_ducks_that_others_step_on() {
    let quiet = beside_a_duck(1, 0.6);
    assert_eq!(quiet.get("Duck.held"), 2.0);
    assert!(!quiet.is("Night.noticed"));
    assert_eq!(beside_a_duck(1, 1.0).get("Duck.held"), 1.0, "at a run");
    assert_eq!(beside_a_duck(0, 0.6).get("Duck.held"), 1.0, "Agnes");
}

/// Amund in the hall on the 18th, looking east, with Mom near enough to hear.
fn ready_to_throw() -> Night {
    let mut night = night();
    let near = |n: &Night| (n.get("Mom.x") - 6.0).hypot(n.get("Mom.z") - 5.5);
    assert!(
        until(&mut night, 60.0, |n| n.get("Mom.mode") == 2.0
            && (2.5..4.0).contains(&near(n))
            && !house()
                .in_view([n.get("Mom.x"), n.get("Mom.z")], [4.4, 5.5])),
        "she is never about"
    );
    night.put_child(4.0, 5.5);
    night.push(0.6, 0.0);
    night.play(0.3);
    night.push(0.0, 0.0);
    night.play(0.1);
    night
}

#[test]
fn a_duck_in_the_air_is_mom_on_her_way() {
    let mut night = ready_to_throw();
    let from = night.child();
    night.press(Key::Space);
    assert_eq!(night.get("Duck.held"), 0.0);
    assert!(
        until(&mut night, 1.5, |n| n.get("Mom.mode") == 4.0),
        "she heard nothing"
    );
    let to = [night.get("Mom.goal_x"), night.get("Mom.goal_z")];
    assert!(
        (to[1] - from[1]).abs() < 0.1 && (2.5..3.6).contains(&(to[0] - from[0])),
        "{from:?} {to:?}"
    );
    assert!(!night.is("Night.noticed"), "she knows who it was");
    // There are no more of them.
    night.press(Key::Space);
    assert_eq!(night.get("Duck.held"), 0.0);
}

impl Fingers for Night {
    fn down(&mut self, id: u64, [x, y]: [f32; 2]) {
        self.run.input.apply(InputEvent::TouchStarted { id, x, y });
        self.see();
    }

    fn slide(&mut self, id: u64, [x, y]: [f32; 2]) {
        self.run.input.apply(InputEvent::TouchMoved { id, x, y });
        self.see();
    }

    fn lift(&mut self, id: u64) {
        self.run.input.apply(InputEvent::TouchEnded { id });
        self.see();
    }

    fn see(&mut self) {
        self.run.present().expect("it lays out");
        self.step();
    }
}

/// More than one of them, on the screen of a phone held upright.
trait Fingers {
    fn down(&mut self, id: u64, at: [f32; 2]);
    fn slide(&mut self, id: u64, to: [f32; 2]);
    fn lift(&mut self, id: u64);
    fn see(&mut self);
}

#[test]
fn one_thumb_aims_while_the_other_one_walks() {
    let mut night = night();
    night.put_child(6.0, 5.5);
    night.see();
    let button = night.run.entity("throw").expect("it exists");
    let at = night.run.on_screen(button).expect("it is on the screen");
    // Onto the button first, and far off it, to the left; nothing is thrown.
    night.down(1, at);
    for i in 1..=10 {
        night.slide(1, [at[0] - 7.0 * i as f32, at[1]]);
    }
    assert_eq!(night.get("Duck.held"), 1.0, "it was thrown by being aimed");
    let target = night.run.entity("target").expect("it exists");
    assert!(
        night.run.world.is_active(target),
        "nobody can see where it goes"
    );
    // And then the other thumb, which walks slowly to the right.
    night.down(2, [120.0, 600.0]);
    for i in 1..=6 {
        night.slide(2, [120.0 + 7.0 * i as f32, 600.0]);
    }
    for _ in 0..20 {
        night.see();
    }
    assert!(
        (0.7..1.3).contains(&night.get("Night.vx")),
        "{}",
        night.get("Night.vx")
    );
    assert_eq!(night.get("Night.ask_z"), 0.0);
    // Letting go of the walk is not letting go of the duck.
    night.lift(2);
    for _ in 0..12 {
        night.see();
    }
    assert_eq!(
        (night.get("Duck.held"), night.get("Night.speed")),
        (1.0, 0.0)
    );
    let [x, _] = night.child();
    night.lift(1);
    night.see();
    assert_eq!(night.get("Duck.held"), 0.0, "it stays in his hand");
    night.play(1.0);
    let duck = night.run.entity("duck-6").expect("it exists");
    let lies = night
        .run
        .world
        .get(duck)
        .and_then(|d| d.transform_3d)
        .expect("it is somewhere")
        .position;
    assert!(
        lies[0] < x - 1.5 && (lies[2] - 5.5).abs() < 0.1,
        "{x} {lies:?}"
    );
}

/// How far somebody still goes in the living room, after a run in at the
/// south end of it, and how much of it Dad hears.
fn stops_after(kid: u8) -> (f32, f32) {
    let mut night = Night::begin(1, kid);
    night.put_child(10.75, 9.3);
    night.push(0.0, -1.0);
    assert!(until(&mut night, 3.0, |n| n.child()[1] < 7.4));
    let [_, z] = night.child();
    night.push(0.0, 0.0);
    night.step();
    night.set("Night.wake", 0.0);
    let mut most = 0.0_f32;
    while night.get("Night.speed") > 0.0 {
        night.step();
        most = most.max(night.get("Night.wake"));
    }
    (z - night.child()[1], most)
}

#[test]
fn alma_slides_and_nobody_hears_it() {
    let (far, heard) = stops_after(2);
    assert!((1.2..2.0).contains(&far), "she slides {far}");
    assert_eq!(heard, 0.0);
    for kid in [0, 1] {
        let (far, _) = stops_after(kid);
        assert!(far < 0.35, "child {kid} slides {far}");
    }
}

#[test]
fn a_slide_goes_over_a_board_without_a_creak() {
    // North past Dad's chair, where the board in front of the tree is.
    let wakes = |slides: bool| {
        let mut night = Night::begin(1, 2);
        night.put_child(10.9, 6.6);
        night.push(0.0, -1.0);
        assert!(until(&mut night, 3.0, |n| n.child()[1] < 4.1));
        if slides {
            night.push(0.0, 0.0);
        }
        night.step();
        night.set("Night.wake", 0.0);
        let past = until(&mut night, 2.0, |n| n.child()[1] < 2.9);
        assert!(past, "she stops at {}", night.child()[1]);
        night.get("Night.wake")
    };
    assert_eq!(wakes(true), 0.0);
    assert!(wakes(false) > 0.1, "{}", wakes(false));
}

/// Somebody who knows the house gets home as any of the three.
fn can_be_won(n: usize) {
    std::thread::scope(|scope| {
        for kid in 0..3 {
            scope.spawn(move || {
                let home = |skill| {
                    (1..=3).any(|seed| {
                        Bot::new(n, skill, seed)
                            .play(&mut Night::begin_with(n, kid, seed).slowly(), 180.0)
                            == Ending::Home
                    })
                };
                assert!(home(GOOD) || home(EXPERT), "child {kid} never gets home");
            });
        }
    });
}

macro_rules! nights_can_be_won {
    ($($name:ident: $n:expr),*) => { $(#[test] fn $name() { can_be_won($n) })* };
}

nights_can_be_won!(the_17th_can_be_won: 0, the_18th_can_be_won: 1, the_19th_can_be_won: 2, the_20th_can_be_won: 3, the_21st_can_be_won: 4, the_22nd_can_be_won: 5, the_23rd_can_be_won: 6, the_24th_can_be_won: 7);

/// As on a phone: on the way somewhere, and then the other thumb.
#[test]
fn a_duck_can_be_thrown_without_standing_still() {
    let mut night = night();
    night.put_child(6.0, 5.5);
    night.see();
    let button = night.run.entity("throw").expect("it exists");
    let at = night.run.on_screen(button).expect("it is on the screen");
    night.down(1, [120.0, 600.0]);
    for i in 1..=6 {
        night.slide(1, [120.0 + 7.0 * i as f32, 600.0]);
    }
    night.down(2, at);
    for i in 1..=10 {
        night.slide(2, [at[0] - 7.0 * i as f32, at[1]]);
    }
    let target = night.run.entity("target").expect("it exists");
    assert!(
        night.run.world.is_active(target),
        "nobody can see where it goes"
    );
    night.lift(2);
    night.see();
    assert_eq!(night.get("Duck.held"), 0.0, "it stays in his hand");
    assert!(night.get("Night.vx") > 0.6, "he stopped for it");
}

#[test]
fn a_duck_stays_in_the_house_and_can_be_fetched_again() {
    let mut night = Night::begin(0, 1);
    let mut thrown = 0;
    for [x, z] in [
        [2.2, 4.1],
        [9.4, 3.9],
        [14.4, 3.2],
        [0.6, 5.5],
        [3.7, 7.2],
        [9.4, 10.4],
        [14.5, 10.4],
    ] {
        for turn in 0..10 {
            let (sin, cos) = (turn as f32 * std::f32::consts::TAU / 10.0).sin_cos();
            night.put_child(x, z);
            night.see();
            let button = night.run.entity("throw").expect("it exists");
            let at = night.run.on_screen(button).expect("it is on the screen");
            night.down(1, at);
            for i in 1..=10 {
                night.slide(
                    1,
                    [at[0] + 12.0 * i as f32 * cos, at[1] + 12.0 * i as f32 * sin],
                );
            }
            night.lift(1);
            night.set("Night.wake", 0.0);
            night.play(1.2);
            if night.get("Duck.held") > 0.0 {
                continue;
            }
            thrown += 1;
            let duck = night.run.entity("duck-6").expect("it exists");
            let lies = night
                .run
                .world
                .get(duck)
                .and_then(|d| d.transform_3d)
                .expect("it is somewhere")
                .position;
            assert!(
                (0.2..14.8).contains(&lies[0]) && (0.2..10.8).contains(&lies[2]),
                "from {x} {z} to {lies:?}"
            );
            // From half a metre off, on tiptoe, whichever way is free: to a hand's
            // breadth from it, or less.
            let near = (0..25).map(|i| {
                [
                    lies[0] + (i % 5) as f32 * 0.05 - 0.1,
                    lies[2] + (i / 5) as f32 * 0.05 - 0.1,
                ]
            });
            let ways =
                near.flat_map(|to| (0..24).map(move |i| (to, (i as f32 * 0.2618).sin_cos())));
            let free = |&([x, z], (sin, cos)): &([f32; 2], (f32, f32))| {
                (0..=9).all(|i| {
                    !house().is_solid([x + sin * i as f32 * 0.06, z + cos * i as f32 * 0.06], 0.2)
                })
            };
            let ([to_x, to_z], (sin, cos)) = ways
                .into_iter()
                .find(free)
                .unwrap_or_else(|| panic!("no way to {lies:?}"));
            night.put_child(to_x + sin * 0.54, to_z + cos * 0.54);
            night.play(0.2);
            night.push(-sin * 0.6, -cos * 0.6);
            night.play(0.7);
            night.push(0.0, 0.0);
            night.play(0.2);
            assert_eq!(night.get("Duck.held"), 1.0, "nobody can get at {lies:?}");
        }
    }
    assert!(thrown > 40, "only {thrown} were thrown");
}
