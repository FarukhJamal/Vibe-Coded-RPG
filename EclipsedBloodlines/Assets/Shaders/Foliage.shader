Shader "EB/Foliage"
{
    Properties
    {
        _MainTex("Leaf cluster", 2D) = "white" {}
        [HDR]_Tint("Lit tint", Color) = (1,1,1,1)
        _Deep("Inner tint", Color) = (.3,.5,.4,1)
        _Glow("Backlight", Color) = (.6,.9,.3,1)
        _Cut("Cutoff", Range(0,1)) = .42
        _Wind("Wind", Range(0,2)) = 1
        _Hue("Per-tree variation", Range(0,1)) = .3
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
        Cull Off
        HLSLINCLUDE
        #include "EB.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _MainTex_ST,_Tint,_Deep,_Glow; float _Cut,_Wind,_Hue;
        CBUFFER_END
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 v:POSITION; float3 n:NORMAL; float4 c:COLOR; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V2 { float4 p:SV_POSITION; float3 ws:TEXCOORD0; float3 n:TEXCOORD1; float3 uv:TEXCOORD2; float4 c:COLOR; };
        V2 com(A i){ V2 o; o.ws=TransformObjectToWorld(i.v.xyz); o.n=TransformObjectToWorldNormal(i.n); o.ws+=EBWindOffset(o.ws,i.c.a*_Wind*.34); float3 r=TransformObjectToWorld(float3(0,0,0)); o.uv=float3(i.uv,frac(r.x*.37+r.z*.71)); o.c=i.c; o.p=TransformWorldToHClip(o.ws); return o; }
        ENDHLSL
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } AlphaToMask On
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            V2 vert(A i){ UNITY_SETUP_INSTANCE_ID(i); return com(i); }
            half4 frag(V2 i):SV_Target
            {
                float4 t=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv.xy); float3 gn=normalize(cross(ddy(i.ws),ddx(i.ws))); float ed=abs(dot(gn,GetWorldSpaceNormalizeViewDir(i.ws))); t.a*=smoothstep(.06,.34,ed); float a=(t.a-_Cut)/max(fwidth(t.a),.0001)+.5; clip(a-.05);
                float3 N=normalize(i.n),V=GetWorldSpaceNormalizeViewDir(i.ws); float ao=saturate(i.c.r*1.25-.2);
                float3 tint=lerp(_Deep.rgb,_Tint.rgb,saturate(ao*1.1)); tint*=lerp(float3(1,1,1),float3(1.18,1.06,.72),(i.uv.z-.4)*_Hue*1.6);
                float3 al=t.rgb*tint*i.c.rgb/max(i.c.r,.05)*(.55+.55*ao);
                float lit; float3 L=EBLight(N,i.ws,V,.45,.55,ao,lit);
                float back=pow(saturate(dot(-V,_MainLightPosition.xyz)*.5+.5),3)*(.35+.65*lit); float3 c=al*L+_Glow.rgb*t.rgb*back*_MainLightColor.rgb*ao*.34;
                return half4(EBFog(c,i.ws),saturate(a));
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #pragma multi_compile_instancing
            V2 vs(A i){ UNITY_SETUP_INSTANCE_ID(i); V2 o=com(i); o.p=EBShadowClip(o.ws,float3(0,0,0)); return o; }
            half4 fs(V2 i):SV_Target { clip(SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv.xy).a-_Cut); return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #pragma multi_compile_instancing
            V2 vs(A i){ UNITY_SETUP_INSTANCE_ID(i); return com(i); }
            half4 fs(V2 i):SV_Target { clip(SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv.xy).a-_Cut); return i.p.z; }
            ENDHLSL
        }
    }
}
