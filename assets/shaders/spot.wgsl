// Written by tools/scene.py from tools/decals.py; change it there.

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
