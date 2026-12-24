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
