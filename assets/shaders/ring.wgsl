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
