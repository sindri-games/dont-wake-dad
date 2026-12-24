// Written by tools/scene.py from tools/decals.py; change it there.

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
    return p.x < 0.0 || p.y < 0.0 || p.x > 15.0 || p.y > 11.0;
}

// Whether anything tall stands between two places on the floor.
fn walled(a: vec2<f32>, b: vec2<f32>) -> f32 {
    var way = b - a;
    way = select(way, vec2<f32>(0.0001), abs(way) < vec2<f32>(0.0001));
    let inv = vec2<f32>(1.0) / way;
    var any = 0.0;
    any = max(any, meets(a, inv, vec4<f32>(-0.1, 4.4, 3.2, 4.6)));
    any = max(any, meets(a, inv, vec4<f32>(4.6, 4.4, 7.0, 4.6)));
    any = max(any, meets(a, inv, vec4<f32>(8.0, 4.4, 10.1, 4.6)));
    any = max(any, meets(a, inv, vec4<f32>(-0.1, 6.4, 3.2, 6.6)));
    any = max(any, meets(a, inv, vec4<f32>(4.2, 6.4, 7.0, 6.6)));
    any = max(any, meets(a, inv, vec4<f32>(8.0, 6.4, 10.1, 6.6)));
    any = max(any, meets(a, inv, vec4<f32>(4.9, -0.1, 5.1, 4.6)));
    any = max(any, meets(a, inv, vec4<f32>(4.9, 6.4, 5.1, 11.1)));
    any = max(any, meets(a, inv, vec4<f32>(9.9, -0.1, 10.1, 1.4)));
    any = max(any, meets(a, inv, vec4<f32>(9.9, 2.8, 10.1, 5.0)));
    any = max(any, meets(a, inv, vec4<f32>(9.9, 6.0, 10.1, 8.5)));
    any = max(any, meets(a, inv, vec4<f32>(9.9, 9.5, 10.1, 11.1)));
    any = max(any, meets(a, inv, vec4<f32>(5.2, 0.1, 6.1, 0.9)));
    any = max(any, meets(a, inv, vec4<f32>(0.1, 7.0, 0.7, 8.6)));
    any = max(any, meets(a, inv, vec4<f32>(12.75, 1.25, 13.65, 2.1)));
    any = max(any, meets(a, inv, vec4<f32>(11.2, 4.4, 12.2, 5.4)));
    any = max(any, meets(a, inv, vec4<f32>(11.2, 7.6, 13.2, 8.4)));
    any = max(any, meets(a, inv, vec4<f32>(10.12, 3.2, 10.45, 4.5)));
    any = max(any, meets(a, inv, vec4<f32>(14.5, 4.6, 14.95, 6.2)));
    return any;
}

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
