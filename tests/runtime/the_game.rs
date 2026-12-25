//! Playing the game the way a person does, and reading back what happened.

use house::{Bot, EXPERT, Ending, GOOD, Night, house};
use sindri_platform::Key;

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
    assert!(until(&mut night, MOM_CATCHES, |n| !n.is("Night.live")), "she walked past");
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
fn hiding_in_plain_sight_fools_nobody() {
    let hide = house().hides[0];
    let mut night = night();
    // Wait under the kitchen table until she is near, then come out and dive
    // back under while she looks.
    night.put_child(hide[0], hide[1]);
    let near = |n: &Night| (n.get("Mom.x") - hide[0]).hypot(n.get("Mom.z") - hide[1]) < 2.6;
    assert!(until(&mut night, 60.0, |n| n.time > 12.0 && near(n)), "she never comes");
    let [mx, mz] = [night.get("Mom.x"), night.get("Mom.z")];
    let yaw = night.get("Mom.yaw").to_radians();
    night.put_child(mx + yaw.cos() * 1.3, mz - yaw.sin() * 1.3);
    assert!(until(&mut night, 0.5, |n| n.is("Mom.sees")), "she does not see");
    night.put_child(hide[0], hide[1]);
    let found = until(&mut night, MOM_CATCHES, |n| !n.is("Night.live"));
    assert!(found || night.get("Mom.mode") >= 4.0, "she lost interest at once");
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
    assert!(night.get("Night.part") >= part, "it had to be started again");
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
    assert!(until(&mut night, 2.0, |n| n.is("Dad.up")), "he slept through it");
    night.push(0.0, 0.0);
    night.put_child(hide[0], hide[1]);
    assert!(until(&mut night, 30.0, |n| !n.is("Dad.up")), "he never sat down again");
    assert!(night.is("Night.live"));
    let dad = [night.get("Dad.x"), night.get("Dad.z")];
    assert!((dad[0] - 11.85).abs() < 0.2 && (dad[1] - 4.9).abs() < 0.2, "{dad:?}");
}

#[test]
fn nothing_moves_while_it_is_paused() {
    let mut night = night();
    night.play(1.0);
    night.press(Key::P);
    let before = [night.get("Mom.x"), night.get("Mom.z"), night.get("Night.x")];
    night.push(1.0, 0.0);
    night.play(2.0);
    assert_eq!(before, [night.get("Mom.x"), night.get("Mom.z"), night.get("Night.x")]);
    night.press(Key::P);
    night.play(0.5);
    assert_ne!(before[2], night.get("Night.x"));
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
    assert!(until(&mut night, 4.0, |n| n.is("Night.carried")), "she left them there");
    let from = night.child();
    night.play(1.5);
    let to = night.child();
    assert!((from[0] - to[0]).hypot(from[1] - to[1]) > 1.0, "{from:?} to {to:?}");
    night.play(3.0);
    // Beside Amund's bed.
    let mom = [night.get("Mom.x"), night.get("Mom.z")];
    assert!(!night.is("Night.carried") && (mom[0] - 2.5).abs() < 1.2 && mom[1] < 2.6, "{mom:?}");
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
                let at = [night.get(&format!("{who}.x")), night.get(&format!("{who}.z"))];
                still = if at == last { still + night.dt } else { 0.0 };
                longest = longest.max(still);
                last = at;
                stops[night.get(&format!("{who}.stop")) as usize] = true;
            }
            // It takes Dad a while to get over the fuse box.
            let most = if tonight.dark { 5.2 } else { 4.0 };
            assert!(longest < most, "night {n}: {who} stood for {longest} s");
            let seen = stops.iter().filter(|s| **s).count();
            assert_eq!(seen, round.stops.len(), "night {n}: {who} skipped a part of the round");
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
    assert_eq!((night.ending(), night.get("Won.stars"), night.get("Won.doors")), (Ending::Home, 7.0, 2.0));
    night.press(Key::Enter);
    night.play(4.0);
    assert!(night.is("Night.live"));
    assert_eq!(night.get("Night.n"), 1.0);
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
    assert!(until(&mut night, 2.0, |n| n.is("Night.riding")), "nobody got on");
    let from = night.child()[0];
    // Over a board that creaks for everybody else, and not a sound.
    night.play(1.6);
    assert!(night.child()[0] > from + 1.5, "he hardly moves: {}", night.child()[0] - from);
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
    let there = |n: &Night| n.is("Nan.awake") == awake && n.get("Nan.left") > 2.5 && (!awake || (n.get("Nan.yaw") - 80.0).abs() < 12.0);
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
    assert!(until(&mut night, 3.0, |n| n.get("Nan.sure") >= 1.0), "she sees nobody");
    assert_eq!(night.get("Night.wake"), 0.0);
    night.put_child(14.4, 8.9);
    assert!(until(&mut night, 3.0, |n| n.get("Night.wake") > 0.0), "Dad heard nothing");
    assert!(until(&mut night, 1.0, |n| n.get("Mom.mode") >= 4.0), "Mom heard nothing");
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
    assert!(until(&mut night, 1.0, |n| n.is("Night.noticed")), "it heard nothing");
    assert!(until(&mut night, 0.3, |n| n.get("Mom.mode") >= 4.0), "nobody told Mom");
    // And she comes all the way.
    night.push(0.0, 0.0);
    night.put_child(2.5, 2.7);
    assert!(until(&mut night, 12.0, |n| (n.get("Mom.x") - 2.4).hypot(n.get("Mom.z") - 4.85) < 1.2), "she did not come");
}

#[test]
fn a_rabbit_is_switched_off_until_mom_finds_it() {
    let mut night = Night::begin(5, 1);
    night.put_child(2.2, 5.4);
    assert!(until(&mut night, 1.6, |n| !n.is("Rabbits.on_0")), "it is still on");
    night.push(-1.0, 0.0);
    night.play(0.5);
    // Out of the run, before they are anywhere else.
    night.push(0.0, 0.0);
    night.play(0.3);
    assert!(!night.is("Night.noticed"));
    // The one by the tree, which she walks past.
    night.put_child(12.0, 1.8);
    assert!(until(&mut night, 1.6, |n| !n.is("Rabbits.on_1")), "it is still on");
    night.put_child(2.5, 2.7);
    assert!(until(&mut night, 60.0, |n| n.is("Rabbits.on_1")), "she never found it");
    assert!(!night.is("Rabbits.on_0"));
    assert!(!night.is("Night.noticed"));
}

/// The 23rd, with Amund out of everybody's way and Dad just at the fuse box.
fn by_the_fuse() -> Night {
    let mut night = Night::begin(6, 1);
    night.play(0.3);
    assert!(!night.is("Power.on"), "the lights are still on");
    assert!(until(&mut night, 45.0, |n| n.is("Power.trying")), "he never finds the fuse");
    night
}

#[test]
fn dad_finds_the_fuse_and_everything_is_lit_up_for_a_moment() {
    let mut night = by_the_fuse();
    // Where the lamp in the hall would shine, if it did.
    night.put_child(5.6, 5.55);
    night.play(0.2);
    assert!(!night.is("Night.lit") && night.get("Power.soon") > 0.85);
    assert!(until(&mut night, 2.5, |n| n.is("Power.blaze")), "nothing comes of it");
    night.play(0.1);
    assert!(night.is("Night.lit"));
    assert!(until(&mut night, 2.0, |n| !n.is("Power.blaze")), "it stays on");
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
    assert!(until(&mut night, 2.4, |n| n.get("Dad.sure") > 0.2), "he sees nothing");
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
    assert!(!until(&mut night, 4.0, |n| n.is("Power.blaze")), "the lights come on by themselves");
}

/// The 24th, with Amund in bed as far as anybody can tell.
fn christmas_eve() -> Night {
    let mut night = Night::begin(7, 1);
    night.play(0.3);
    assert!(night.is("Santa.up") && night.is("Night.giving"), "it is not Christmas");
    night
}

/// Whether nobody who walks about is anywhere near.
fn alone(night: &Night, [x, z]: [f32; 2]) -> bool {
    let far = |who: &str| (night.get(&format!("{who}.x")) - x).hypot(night.get(&format!("{who}.z")) - z);
    house::WALKERS.iter().all(|who| !night.is(&format!("{who}.up")) || far(who) > 4.0)
}

/// Picks up as many of the presents as asked, wherever they are, and goes back
/// to bed with them.
fn fetch(night: &mut Night, many: usize) {
    let treats = &night.tonight().treats;
    for [x, z] in treats.iter().filter(|t| t[0] >= 0.0).take(many) {
        let load = night.get("Night.load");
        assert!(until(night, 60.0, |n| alone(n, [*x, *z])), "somebody is always there");
        night.put_child(*x, *z);
        assert!(until(night, 1.6, |n| n.get("Night.load") > load), "it stays where it is");
        night.put_child(2.5, 3.6);
        night.play(0.1);
    }
}

/// Puts down what they carry, as soon as Santa is out of the way.
fn give(night: &mut Night) {
    let [x, z, _] = house().give;
    assert!(until(night, 60.0, |n| alone(n, [x, z])), "somebody is always there");
    night.put_child(x, z + 0.8);
    assert!(until(night, 3.0, |n| n.get("Night.load") == 0.0), "nothing is put down");
    night.put_child(2.5, 2.6);
    night.play(0.2);
}

/// Somewhere to stand so far from Santa, with nothing in between, and as much
/// behind him as there is room for.
fn behind_santa(night: &Night, far: f32) -> [f32; 2] {
    let (at, yaw) = ([night.get("Santa.x"), night.get("Santa.z")], night.get("Santa.yaw"));
    let round = [180.0, 150.0, 210.0, 120.0, 240.0, 90.0, 270.0_f32].map(|a| (yaw + a).to_radians());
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
        assert!(night.get("Santa.sure") == 0.0 && night.get("Santa.mode") < 4.0, "he noticed");
    }
    // And in the light of it, behind his back all the same.
    night.push(0.0, 0.0);
    let [x, z] = behind_santa(&night, 1.6);
    night.put_child(x, z);
    assert!(until(&mut night, 1.0, |n| n.get("Santa.sure") > 0.2), "he sees nothing");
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
    assert!(until(&mut night, 4.0, |n| n.is("Night.carried")), "he left them there");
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
    assert_eq!((night.get("Night.load"), night.get("Night.got")), (need as f32, 0.0));
    night.put_child(2.5, 2.6);
    night.play(0.5);
    assert!(night.is("Night.live"), "all of it is still in their arms");
    give(&mut night);
    assert_eq!((night.get("Night.got"), night.ending()), (need as f32, Ending::Home));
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
    assert!(until(&mut night, MOM_CATCHES, |n| !n.is("Night.live")), "she walked past");
    night.play(6.0);
    night.press(Key::Enter);
    night.play(6.5);
    assert!(night.is("Night.live"), "no new night");
    assert_eq!((night.get("Night.load"), night.get("Night.got"), night.get("Night.taken")), (0.0, 0.0, 0.0));
}

#[test]
fn after_christmas_eve_comes_the_morning() {
    let mut night = christmas_eve();
    // By then every door is open.
    night.set("Won.doors", 8.0);
    fetch(&mut night, 3);
    give(&mut night);
    assert_eq!((night.ending(), night.get("Night.got")), (Ending::Home, 3.0));
    night.play(4.5);
    night.press(Key::Enter);
    night.play(0.5);
    assert!(night.is("Morning.on") && !night.is("Morning.done"), "nobody wakes up");
    // Everybody looks at what they got, and that is that.
    assert!(until(&mut night, 40.0, |n| n.is("Morning.done")), "it goes on for ever");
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

/// Somebody who knows the house gets home as any of the three.
fn can_be_won(n: usize) {
    std::thread::scope(|scope| {
        for kid in 0..3 {
            scope.spawn(move || {
                let home = |skill| (1..=3).any(|seed| Bot::new(n, skill, seed).play(&mut Night::begin_with(n, kid, seed).slowly(), 180.0) == Ending::Home);
                assert!(home(GOOD) || home(EXPERT), "child {kid} never gets home");
            });
        }
    });
}

macro_rules! nights_can_be_won {
    ($($name:ident: $n:expr),*) => { $(#[test] fn $name() { can_be_won($n) })* };
}

nights_can_be_won!(the_17th_can_be_won: 0, the_18th_can_be_won: 1, the_19th_can_be_won: 2, the_20th_can_be_won: 3, the_21st_can_be_won: 4, the_22nd_can_be_won: 5, the_23rd_can_be_won: 6, the_24th_can_be_won: 7);
