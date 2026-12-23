#ifndef EB_COMMON
#define EB_COMMON
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
// ---- world state pushed by Atmosphere.cs ----
float4 _EBFogColor;    // rgb far mist, a density
float4 _EBFogSun;      // rgb glow towards the light, a power
float4 _EBFogParams;   // x start, y height falloff, z base height, w max opacity
float4 _EBShadowTint;  // painted shadow colour
float4 _EBAmbSky,_EBAmbMid,_EBAmbLow;
float4 _EBWind;        // xz direction, z strength, w speed
float4 _EBGrassA, _EBGrassB, _EBGrassTip, _EBMossTint;
float4 _EBPlayer;      // xyz position, w radius
float4 _EBWorld;       // xy origin, z 1/size, w height scale
TEXTURE2D(_EBNoise); SAMPLER(sampler_EBNoise);
TEXTURE2D(_EBHeightMap); SAMPLER(sampler_EBHeightMap);   // r height, g grass density, b wetness, a tint

float3 EBAmbient(float3 N) { return lerp(_EBAmbMid.rgb, N.y > 0 ? _EBAmbSky.rgb : _EBAmbLow.rgb, abs(N.y)); }
float4 EBNoise(float2 uv) { return SAMPLE_TEXTURE2D_LOD(_EBNoise, sampler_EBNoise, uv, 0); }

float3 EBFog(float3 col, float3 ws)
{
    float3 v = ws - _WorldSpaceCameraPos; float d = length(v); float3 dir = v / max(d, .001);
    float n = EBNoise(ws.xz * .008 + _Time.y * .006).r;
    float h = exp(-max(0, ws.y - _EBFogParams.z) * _EBFogParams.y);
    float f = 1 - exp(-max(0, d - _EBFogParams.x) * _EBFogColor.a * (.35 + h * (.75 + n * .6)));
    f = min(f, _EBFogParams.w);
    float s = pow(saturate(dot(dir, _MainLightPosition.xyz) * .5 + .5), _EBFogSun.a);
    return lerp(col, lerp(_EBFogColor.rgb, _EBFogSun.rgb, s), f);
}

float3 EBWindOffset(float3 ws, float w)
{
    float t = _Time.y * _EBWind.w; float2 d = _EBWind.xy;
    float g = EBNoise(ws.xz * .012 - d * t * .035).r;
    float s = sin(t * 2.1 + ws.x * .7 + ws.z * .5) * .35 + sin(t * 5.3 + ws.x * 2.3 + ws.y * 1.7) * .12;
    float a = (g * 1.3 - .25 + s * .5) * _EBWind.z * w;
    return float3(d.x * a, -abs(a) * .22 + sin(t * 4 + ws.z * 3) * .03 * w, d.y * a);
}

// soft painted ramp: warm lit side, tinted shadow side
float3 EBLight(float3 N, float3 ws, float3 V, float wrap, float sharp, float ao, out float lit)
{
    float4 sc = TransformWorldToShadowCoord(ws); Light m = GetMainLight(sc);
    float nl = dot(N, m.direction); float r = saturate((nl + wrap) / (1 + wrap));
    r = lerp(r, smoothstep(.12, .62, r), sharp); lit = r * m.shadowAttenuation;
    float3 c = m.color * lit + _EBShadowTint.rgb * (1 - lit) * (.55 + .45 * ao);
    c += EBAmbient(N) * ao;
#ifdef _ADDITIONAL_LIGHTS
    uint n = GetAdditionalLightsCount();
    for (uint i = 0; i < n; i++) { Light l = GetAdditionalLight(i, ws); c += l.color * l.distanceAttenuation * saturate(dot(N, l.direction) * .6 + .4); }
#endif
    return c;
}
float3 EBShadowPos(float3 ws, float3 n)
{
    return ws;
}
float3 _LightDirection; float3 _LightPosition;
float4 EBShadowClip(float3 ws, float3 n)
{
    float4 p = TransformWorldToHClip(ApplyShadowBias(ws, n, _LightDirection));
#if UNITY_REVERSED_Z
    p.z = min(p.z, UNITY_NEAR_CLIP_VALUE);
#else
    p.z = max(p.z, UNITY_NEAR_CLIP_VALUE);
#endif
    return p;
}
float3 EBGroundColor(float2 xz)
{
    float n = EBNoise(xz * .021).r, k = EBNoise(xz * .11 + 3.1).g;
    return lerp(_EBGrassA.rgb, _EBGrassB.rgb, saturate(n * 1.5 - .25 + (k - .5) * .45));
}
#endif
