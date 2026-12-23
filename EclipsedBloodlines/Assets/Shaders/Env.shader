Shader "EB/Env"
{
    Properties
    {
        _MainTex("Painted detail", 2D) = "white" {}
        [HDR]_Tint("Tint", Color) = (1,1,1,1)
        [HDR]_Emission("Emission (x vertex colour)", Color) = (0,0,0,0)
        _UV("UV scale", Float) = 1
        _Moss("Moss on upward faces", Range(0,1)) = 0
        _Spec("Specular", Range(0,2)) = 0
        _Gloss("Gloss", Range(4,128)) = 24
        _Triplanar("World-space triplanar", Range(0,1)) = 0
        _Pulse("Emission pulse", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.CullMode)]_Cull("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Cull [_Cull]
        HLSLINCLUDE
        #include "EB.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _MainTex_ST, _Tint, _Emission; float _UV, _Moss, _Spec, _Gloss, _Triplanar, _Pulse, _Cull;
        CBUFFER_END
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 v:POSITION; float3 n:NORMAL; float4 c:COLOR; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V2 { float4 p:SV_POSITION; float3 ws:TEXCOORD0; float3 n:TEXCOORD1; float2 uv:TEXCOORD2; float4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        ENDHLSL
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            V2 vert(A i){ V2 o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i,o); o.ws=TransformObjectToWorld(i.v.xyz); o.p=TransformWorldToHClip(o.ws); o.n=TransformObjectToWorldNormal(i.n); o.uv=i.uv*_UV; o.c=i.c; return o; }
            half4 frag(V2 i, bool face:SV_IsFrontFace):SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                float3 N=normalize(i.n); if(!face) N=-N; float3 V=GetWorldSpaceNormalizeViewDir(i.ws);
                float3 t=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv).rgb;
                if(_Triplanar>.5){ float3 b=pow(abs(N),4); b/=b.x+b.y+b.z; float3 q=i.ws*.22*_UV; t=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,q.zy).rgb*b.x+SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,q.xz).rgb*b.y+SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,q.xy).rgb*b.z; }
                float3 al=t*i.c.rgb*_Tint.rgb*1.18; float ao=saturate(dot(i.c.rgb,.45)+.35);
                float mn=EBNoise(i.ws.xz*.16+i.ws.y*.07).g, mn2=EBNoise(i.ws.xz*.9).r;
                float m=smoothstep(1.05-_Moss*.75,1.28-_Moss*.75,N.y*.62+mn*.55+mn2*.12)*step(.001,_Moss);
                float3 mc=lerp(_EBGrassA.rgb,_EBGrassB.rgb,mn2)*_EBMossTint.rgb*(.65+.5*mn2); al=lerp(al,mc*(.45+.55*ao),m);
                float lit; float3 L=EBLight(N,i.ws,V,.35,.7,ao,lit); float3 c=al*L;
                float3 H=normalize(V+_MainLightPosition.xyz); float s=pow(saturate(dot(N,H)),_Gloss)*_Spec*(1-m); c+=s*_MainLightColor.rgb*lerp(al,1,.35)*(.25+.75*lit);
                float fr=pow(1-saturate(dot(N,V)),4); c+=fr*EBAmbient(N)*(.3+_Spec*.5);
                c+=_Emission.rgb*i.c.rgb*t*(1-_Pulse*.45*(sin(_Time.y*2+i.ws.x+i.ws.z)*.5+.5));
                return half4(EBFog(c,i.ws),1);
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
            float4 vs(A i):SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); return EBShadowClip(TransformObjectToWorld(i.v.xyz),TransformObjectToWorldNormal(i.n)); }
            half4 fs():SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            #pragma multi_compile_instancing
            float4 vs(A i):SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); return TransformObjectToHClip(i.v.xyz); }
            half4 fs(float4 p:SV_POSITION):SV_Target { return p.z; }
            ENDHLSL
        }
    }
}
