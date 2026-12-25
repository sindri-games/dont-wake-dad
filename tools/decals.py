"""What is painted on the floor: where somebody can see, how far a noise
carries, where to hide. Each is a flat sprite with a shader of its own, written
from here as `assets/shaders/*.wgsl`, so that the walls a look or a sound meets
are the very ones in `tools/house.py`.

A decal lies on the floor without turning, so its middle can be worked out from
any of its pixels. What it means by its four numbers is said in each. Those that
reach as far as their second number are drawn no larger than that: a script
scales them by `decal_size` (effects.decay).
"""
import house

HEAD = """// Written by tools/scene.py from tools/decals.py; change it there.
"""

WALLS = """
// Whether the line from `a`, one over `way` being `inv`, meets a box.
fn meets(a: vec2<f32>, inv: vec2<f32>, box: vec4<f32>) -> f32 {
    let one = (box.xy - a) * inv;
    let two = (box.zw - a) * inv;
    let lo = min(one, two);
    let hi = max(one, two);
    let into = max(lo.x, lo.y);
    let past = min(hi.x, hi.y);
    return select(0.0, 1.0, into <= past && past >= 0.0 && into <= 1.0);
}

// Whether a place is not on the floor of the house at all.
fn outside(p: vec2<f32>) -> bool {
    return p.x < 0.0 || p.y < 0.0 || p.x > @W@ || p.y > @D@;
}

// Whether anything tall stands between two places on the floor.
fn walled(a: vec2<f32>, b: vec2<f32>) -> f32 {
    var way = b - a;
    way = select(way, vec2<f32>(0.0001), abs(way) < vec2<f32>(0.0001));
    let inv = vec2<f32>(1.0) / way;
    var any = 0.0;
@BOXES@
    return any;
}
"""

SIGHT = """
const TAU: f32 = 6.2831853;

// Where somebody can see. params: which way they look, how far, half how wide
// (radians), and how far out they are sure already. The tint's alpha fades it.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let out = (input.local_uv - vec2<f32>(0.5)) * 2.0 * (input.params.y + 0.06);
    let far = length(out);
    let reach = input.params.y;
    if far > reach + 0.05 {
        return vec4<f32>(0.0);
    }
    var off = atan2(-out.y, out.x) - input.params.x;
    off = abs(off - TAU * round(off / TAU));
    let half = input.params.z;
    // Right beside them, all the way round.
    let near = 1.0 - smoothstep(0.76, 0.8, far);
    let aside = (half - off) * max(far, 0.3);
    if aside < -0.02 && near <= 0.0 {
        return vec4<f32>(0.0);
    }
    let p = input.world_position.xz;
    if outside(p) || walled(p - out, p) > 0.5 {
        return vec4<f32>(0.0);
    }
    let within = max(near, smoothstep(-0.015, 0.015, aside));
    let end = 1.0 - smoothstep(reach - 0.05, reach, far);
    // The rim, so that the edge is never in doubt.
    let rim = max(1.0 - smoothstep(0.02, 0.055, abs(aside)) * 1.0, smoothstep(reach - 0.1, reach - 0.05, far)) * (1.0 - near);
    let ripple = 0.5 + 0.5 * sin((far - input.time * 1.3) * 9.0);
    let sure = input.params.w;
    let red = 1.0 - smoothstep(sure - 0.06, sure, far);
    let front = (1.0 - smoothstep(0.0, 0.09, abs(far - sure))) * step(0.06, sure);
    let calm = mix(vec3<f32>(1.0, 0.6, 0.1), vec3<f32>(1.0, 0.3, 0.04), smoothstep(0.0, 0.8, sure));
    var ink = mix(calm, vec3<f32>(1.0, 0.05, 0.08), red);
    ink = mix(ink, vec3<f32>(1.0, 0.75, 0.6), front * 0.7);
    var much = 0.24 + 0.07 * ripple + rim * 0.4;
    much = mix(much, 0.44 + rim * 0.2, red);
    much = max(much, front * 0.8);
    return vec4<f32>(ink, much * within * end * input.color.a);
}
"""

RING = """
// A noise on its way out. params: how far it has got, how far it goes, what it
// was (0 soft, 1 loud, 2 heard) and how much of it is left. Round a corner a
// sound has further to go, as it has for those who listen.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let out = (input.local_uv - vec2<f32>(0.5)) * 2.0 * (input.params.y + 0.06);
    let goes = input.params.y;
    var far = length(out);
    if far > goes + 0.02 {
        return vec4<f32>(0.0);
    }
    let p = input.world_position.xz;
    if outside(p) {
        return vec4<f32>(0.0);
    }
    if input.params.z < 1.5 {
        far = far * (1.0 + 0.4 * walled(p - out, p));
    }
    let now = input.params.x;
    let thick = 0.05 + 0.03 * goes;
    let wave = (1.0 - smoothstep(0.0, thick, abs(far - now)));
    let trail = smoothstep(now - 1.1, now, far) * step(far, now) * 0.22;
    // Where it stops, faintly.
    let end = (1.0 - smoothstep(0.015, 0.05, abs(far - goes + 0.03))) * 0.55;
    let inside = step(far, goes);
    var ink = vec3<f32>(0.3, 0.5, 1.0);
    var bold = 0.5;
    if input.params.z > 0.5 { ink = vec3<f32>(1.0, 0.36, 0.05); bold = 0.85; }
    if input.params.z > 1.5 { ink = vec3<f32>(1.0, 0.04, 0.12); bold = 1.0; }
    return vec4<f32>(ink, max(max(wave, trail), end) * bold * inside * input.params.w * input.color.a);
}
"""

SPOT = """
const TAU: f32 = 6.2831853;

// Somewhere worth standing. params: its radius, how clearly it shows, how full
// it is (a present shaken, or somebody hidden) and 0 to hide, 1 for a present,
// 2 for bed.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let out = (input.local_uv - vec2<f32>(0.5)) * 2.6;
    let far = length(out);
    let wide = input.params.x;
    let show = input.params.y;
    if show <= 0.0 || far > wide + 0.12 {
        return vec4<f32>(0.0);
    }
    let turn = atan2(out.x, -out.y) / TAU + 0.5;
    var ink = vec3<f32>(0.1, 0.75, 0.68);
    if input.params.w > 0.5 { ink = vec3<f32>(1.0, 0.62, 0.12); }
    if input.params.w > 1.5 { ink = vec3<f32>(0.25, 0.65, 1.0); }
    let line = 1.0 - smoothstep(0.02, 0.035, abs(far - wide));
    let dash = smoothstep(0.42, 0.5, abs(fract(turn * 14.0 + input.time * 0.12) - 0.5) * 2.0);
    let full = input.params.z;
    let bold = 1.0 - smoothstep(0.045, 0.06, abs(far - wide));
    // Counted clockwise from the top.
    let done = step(fract(turn + 0.5), full);
    let glow = (1.0 - smoothstep(0.0, wide, far)) * 0.0 + step(far, wide) * (0.1 + 0.16 * full);
    let much = max(max(line * dash * 0.7, bold * done), glow);
    return vec4<f32>(ink, much * show * input.color.a);
}
"""

LISTEN = """
const TAU: f32 = 6.2831853;

// What a baby monitor hears, which is everything inside it. params: how far,
// how awake it is, how alarmed, and how nearly somebody has switched it off.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let covers = input.params.x;
    let out = (input.local_uv - vec2<f32>(0.5)) * 2.0 * (covers + 0.06);
    let far = length(out);
    if far > covers + 0.03 {
        return vec4<f32>(0.0);
    }
    let on = input.params.y;
    let hot = input.params.z;
    let done = input.params.w;
    let p = input.world_position.xz;
    let turn = atan2(out.x, -out.y) / TAU + 0.5;
    // Round it while it is being switched off, counted from the top.
    let arc = 1.0 - smoothstep(0.03, 0.045, abs(far - 0.44));
    let part = arc * step(0.001, done) * (0.25 + 0.75 * step(fract(turn + 0.5), done));
    if on <= 0.0 || outside(p) || walled(p - out, p) > 0.5 {
        return vec4<f32>(vec3<f32>(1.0, 0.85, 0.4), part * input.color.a);
    }
    // It listens, so the waves run inwards.
    let wave = pow(0.5 + 0.5 * sin((far + input.time * (0.55 + hot)) * 11.0), 5.0);
    let dash = smoothstep(0.3, 0.4, abs(fract(turn * 22.0 + input.time * 0.1) - 0.5) * 2.0);
    let rim = (1.0 - smoothstep(0.022, 0.04, abs(far - covers + 0.02))) * max(dash, hot);
    let ink = mix(vec3<f32>(0.12, 0.95, 0.42), vec3<f32>(1.0, 0.05, 0.12), hot);
    let much = (0.07 + 0.13 * wave * (0.35 + 0.65 * far / covers) + rim * 0.62 + hot * 0.16) * on;
    return vec4<f32>(mix(ink, vec3<f32>(1.0, 0.85, 0.4), part), max(much, part) * input.color.a);
}
"""

SNORE = """
// A snore or a hum, rolling out over whatever else there is to hear. params: how
// far it covers, how strong it is, west of where nobody sees it, and how wide
// the sprite is.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let out = (input.local_uv - vec2<f32>(0.5)) * input.params.w;
    let far = length(out);
    let covers = input.params.x;
    let show = input.params.y;
    if show <= 0.0 || far > covers || input.world_position.x < input.params.z {
        return vec4<f32>(0.0);
    }
    let wave = pow(0.5 + 0.5 * sin((far - input.time * 1.15) * 5.2), 3.0);
    let fade = 1.0 - smoothstep(covers * 0.35, covers, far);
    return vec4<f32>(vec3<f32>(0.42, 0.55, 1.0), wave * fade * 0.34 * show * input.color.a);
}
"""


FLAKES = """
fn dice(p: vec2<f32>) -> vec2<f32> {
    let q = vec2<f32>(dot(p, vec2<f32>(127.1, 311.7)), dot(p, vec2<f32>(269.5, 183.3)));
    return fract(sin(q) * 43758.547);
}

// Flakes, one to a square of `wide`, round whichever way they are looked at.
fn flakes(p: vec2<f32>, wide: f32, fall: f32, seed: f32, time: f32, squash: f32) -> f32 {
    let q = vec2<f32>(p.x + time * 0.16 + sin(time * 0.7 + p.y * 0.3 + seed) * wide * 0.3, p.y + time * fall);
    let square = floor(q / wide);
    let luck = dice(square + vec2<f32>(seed));
    let off = (q - (square + vec2<f32>(0.2) + 0.6 * luck) * wide) * vec2<f32>(1.0, squash);
    let big = wide * (0.035 + 0.05 * luck.x);
    return (1.0 - smoothstep(big * 0.25, big, length(off))) * (0.45 + 0.55 * luck.y);
}
"""

SNOWFALL = """
// Snow coming down behind the house. params: how much of an upright line is
// left as the camera looks down at it, how much of it falls, and how light the
// day is.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let p = input.world_position.xy;
    let t = input.time;
    let s = input.params.x;
    let some = max(max(flakes(p, 0.42, 0.8, 1.0, t, s) * 0.6, flakes(p, 0.7, 1.15, 5.0, t, s) * 0.85), flakes(p, 1.15, 1.6, 9.0, t, s));
    let ink = mix(vec3<f32>(0.62, 0.74, 1.0), vec3<f32>(1.0), input.params.z);
    return vec4<f32>(ink, some * input.params.y * input.color.a);
}
"""

PANES = """
// The same through every window, with some of it on the sill and ice in the
// corners. params: how much there is to be seen of it.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let p = input.world_position.xy;
    var x = 100.0;
@WINDOWS@
    let y = p.y - 1.6;
    if abs(x) > 0.6 || abs(y) > 0.475 {
        return vec4<f32>(0.0);
    }
    let t = input.time;
    let some = max(flakes(p, 0.15, 0.2, 1.0, t, 0.9) * 0.6, flakes(p, 0.24, 0.32, 5.0, t, 0.9) * 0.9);
    let heap = 1.0 - smoothstep(0.0, 0.02, y + 0.43 - 0.05 * sin(p.x * 5.0 + 1.0) - 0.16 * smoothstep(0.35, 0.62, abs(x)));
    let corner = smoothstep(0.86, 1.25, length(vec2<f32>(x / 0.6, y / 0.475)) + 0.05 * sin(p.x * 41.0 + sin(p.y * 37.0) * 2.0));
    let ink = mix(vec3<f32>(0.5, 0.64, 1.0), vec3<f32>(0.62, 0.72, 1.0), heap);
    return vec4<f32>(ink, max(max(some, heap), corner * 0.5) * input.params.x * input.color.a);
}
"""


def windows():
    return "\n".join(f"    x = select(x, p.x - {float(x)}, abs(p.x - {float(x)}) < abs(x));" for x in house.WINDOWS)


def boxes():
    return "\n".join(f"    any = max(any, meets(a, inv, vec4<f32>({', '.join(f'{v:.4g}' if '.' in f'{v:.4g}' else f'{v:.1f}' for v in b)})));"
                     for b in house.walls())


def shaders():
    walls = WALLS.replace("@BOXES@", boxes()).replace("@W@", f"{house.WIDE}").replace("@D@", f"{house.DEEP}")
    return {"sight": HEAD + walls + SIGHT, "ring": HEAD + walls + RING,
            "listen": HEAD + walls + LISTEN, "spot": HEAD + SPOT, "snore": HEAD + SNORE,
            "snowfall": HEAD + FLAKES + SNOWFALL, "panes": HEAD + FLAKES + PANES.replace("@WINDOWS@", windows())}


def write(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in shaders().items():
        (folder / f"{name}.wgsl").write_text(text)
