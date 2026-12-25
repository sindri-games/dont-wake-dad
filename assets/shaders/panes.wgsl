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

// The same through every window, with some of it on the sill and ice in the
// corners. params: how much there is to be seen of it.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let p = input.world_position.xy;
    var x = 100.0;
    x = select(x, p.x - 2.5, abs(p.x - 2.5) < abs(x));
    x = select(x, p.x - 8.0, abs(p.x - 8.0) < abs(x));
    x = select(x, p.x - 14.2, abs(p.x - 14.2) < abs(x));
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
