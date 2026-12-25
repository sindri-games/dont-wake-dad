// Written by tools/scene.py from tools/decals.py; change it there.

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
