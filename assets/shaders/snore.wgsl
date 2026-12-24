// Written by tools/scene.py from tools/decals.py; change it there.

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
