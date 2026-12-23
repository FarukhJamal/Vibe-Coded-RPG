Shader "EB/Water"
{
    Properties
    {
        _Shallow("Shallow", Color) = (.35,.85,.75,.35)
        _Deep("Deep", Color) = (.04,.3,.42,.94)
        _Foam("Foam", Color) = (.92,1,.97,1)
        [HDR]_Sky("Sky reflection", Color) = (.45,.8,.85,1)
        _Flow("Flow xy, scale, speed", Vector) = (0,1,.12,.5)
        _Depth("Depth fade", Float) = 1.6
        _Fall("Waterfall", Range(0,1)) = 0
        [HDR]_Glow("Glow", Color) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-50" }
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "EB.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Shallow,_Deep,_Foam,_Sky,_Flow,_Glow; float _Depth,_Fall;
            CBUFFER_END
            struct A { float4 v:POSITION; float3 n:NORMAL; float2 uv:TEXCOORD0; };
            struct V2 { float4 p:SV_POSITION; float3 ws:TEXCOORD0; float2 uv:TEXCOORD1; float4 sp:TEXCOORD2; float3 n:TEXCOORD3; };
            V2 vert(A i){ V2 o; o.ws=TransformObjectToWorld(i.v.xyz); o.p=TransformWorldToHClip(o.ws); o.uv=i.uv; o.sp=ComputeScreenPos(o.p); o.n=TransformObjectToWorldNormal(i.n); return o; }
            half4 frag(V2 i):SV_Target
            {
                float t=_Time.y*_Flow.w; float3 V=GetWorldSpaceNormalizeViewDir(i.ws); float2 s=i.sp.xy/i.sp.w;
                if(_Fall>.5){ float a=EBNoise(float2(i.uv.x*1.3,i.uv.y*.22+t*.9)).g,b=EBNoise(float2(i.uv.x*3.1+.3,i.uv.y*.4+t*1.5)).r; float f=smoothstep(.42,.75,a*.6+b*.55); f=max(f,smoothstep(.16,.0,frac(i.uv.y/50.)*50/6)*.0); float e=smoothstep(0,.09,i.uv.x)*smoothstep(1,.91,i.uv.x); float3 c=lerp(_Deep.rgb*.6+_Shallow.rgb*.5,_Foam.rgb,f)*(_MainLightColor.rgb*.55+_EBAmbSky.rgb+_EBShadowTint.rgb*.4)+_Glow.rgb*f; return half4(EBFog(c,i.ws),e*(.62+.38*f)); }
                float2 q=i.ws.xz*_Flow.z; float n1=EBNoise(q+_Flow.xy*t*.09).r,n2=EBNoise(q*2.3-_Flow.xy*t*.06+.4).g,n3=EBNoise(q*5+_Flow.xy*t*.2).r; float2 g=float2(n1-n2,n2-n3); float3 N=normalize(float3(g.x*.16,1,g.y*.16));
                float d0=LinearEyeDepth(SampleSceneDepth(s),_ZBufferParams)-i.sp.w; float2 rs=s+g*.03*saturate(d0); float d=LinearEyeDepth(SampleSceneDepth(rs),_ZBufferParams)-i.sp.w; if(d<0){ d=d0; rs=s; } float3 under=SampleSceneColor(rs);
                float k=1-exp(-max(d,0)/_Depth); float4 col=lerp(_Shallow,_Deep,k); float fr=.05+.95*pow(1-saturate(dot(V,N)),4); float sh=MainLightRealtimeShadow(TransformWorldToShadowCoord(i.ws)); float3 lc=_MainLightColor.rgb*(.35+.65*sh)*.6+_EBAmbSky.rgb+_EBShadowTint.rgb*.3;
                float3 c=lerp(under*lerp(float3(1,1,1),_Shallow.rgb*1.2,.6),col.rgb*lc,col.a); c=lerp(c,lerp(_Deep.rgb*.7+_Shallow.rgb*.4,_Sky.rgb,.55)*(.55+.45*sh),fr*.62);
                float3 H=normalize(V+_MainLightPosition.xyz); c+=pow(saturate(dot(normalize(float3(g.x*1.5,1,g.y*1.5)),H)),180)*_MainLightColor.rgb*3*sh;
                float edge=saturate(1-d0/(.10+n2*.22)); float foam=smoothstep(.45,.85,edge+n3*.35*edge)*.7+smoothstep(.78,.84,n1*.55+n3*.5)*.18; c=lerp(c,_Foam.rgb*lc,saturate(foam)*.85); c+=_Glow.rgb*(.5+n1)*(.35+.65*k);
                return half4(EBFog(c,i.ws),1);
            }
            ENDHLSL
        }
    }
}
