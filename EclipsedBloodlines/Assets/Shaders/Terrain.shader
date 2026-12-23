Shader "EB/Terrain"
{
    Properties
    {
        _Grass("Grass", 2D) = "white" {}
        _Path("Cobble (a=joint)", 2D) = "white" {}
        _Dirt("Dirt", 2D) = "white" {}
        _Rock("Rock", 2D) = "white" {}
        _PathTint("Path tint", Color) = (.75,.78,.75,1)
        _DirtTint("Dirt tint", Color) = (.5,.4,.32,1)
        _RockTint("Rock tint", Color) = (.5,.55,.55,1)
        [HDR]_CrackGlow("Joint glow", Color) = (0,0,0,1)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "EB.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _PathTint,_DirtTint,_RockTint,_CrackGlow;
        CBUFFER_END
        TEXTURE2D(_Grass); TEXTURE2D(_Path); TEXTURE2D(_Dirt); TEXTURE2D(_Rock); SAMPLER(sampler_Grass);
        struct A { float4 v:POSITION; float3 n:NORMAL; float4 c:COLOR; };
        struct V2 { float4 p:SV_POSITION; float3 ws:TEXCOORD0; float3 n:TEXCOORD1; float4 c:COLOR; };
        ENDHLSL
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            V2 vert(A i){ V2 o; o.ws=TransformObjectToWorld(i.v.xyz); o.p=TransformWorldToHClip(o.ws); o.n=TransformObjectToWorldNormal(i.n); o.c=i.c; return o; }
            half4 frag(V2 i):SV_Target
            {
                float3 N=normalize(i.n),V=GetWorldSpaceNormalizeViewDir(i.ws); float2 q=i.ws.xz; float n=EBNoise(q*.13).g,n2=EBNoise(q*.55).r;
                float3 g=SAMPLE_TEXTURE2D(_Grass,sampler_Grass,q*.17).rgb*EBGroundColor(q)*1.12;
                float4 pt=SAMPLE_TEXTURE2D(_Path,sampler_Grass,q*.27); float3 d=SAMPLE_TEXTURE2D(_Dirt,sampler_Grass,q*.2).rgb*_DirtTint.rgb*1.2;
                float3 b=pow(abs(N),3); b/=b.x+b.y+b.z; float3 w=i.ws*.13; float3 r=(SAMPLE_TEXTURE2D(_Rock,sampler_Grass,w.zy).rgb*b.x+SAMPLE_TEXTURE2D(_Rock,sampler_Grass,w.xz).rgb*b.y+SAMPLE_TEXTURE2D(_Rock,sampler_Grass,w.xy).rgb*b.z)*_RockTint.rgb*1.2;
                float slope=1-N.y; float rk=saturate(smoothstep(.24,.4,slope+n*.12)+i.c.b); float dw=smoothstep(.3,.62,i.c.g+(n-.5)*.5+(n2-.5)*.2); 
                float3 al=lerp(g,d,dw); al=lerp(al,r,rk);
                float pw=i.c.r+(n-.5)*.55+(n2-.5)*.18; float stone=smoothstep(.42,.6,pw)*pt.a; float bed=smoothstep(.34,.5,pw);
                float3 mossy=lerp(g*.72,d*.8,.35); al=lerp(al,mossy,bed*.8*(1-rk)); float3 pc=pt.rgb*_PathTint.rgb*1.15; pc=lerp(pc,pc*(_EBGrassB.rgb*1.6+.15),smoothstep(.5,.8,n)*.45); al=lerp(al,pc,stone);
                al*=lerp(1,.62,i.c.a); float lit; float3 c=al*EBLight(N,i.ws,V,.3,.45,1,lit);
                c+=_CrackGlow.rgb*bed*(1-pt.a)*(.6+.4*sin(_Time.y+n*20)); return half4(EBFog(c,i.ws),1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            float4 vs(A i):SV_POSITION { return EBShadowClip(TransformObjectToWorld(i.v.xyz),TransformObjectToWorldNormal(i.n)); }
            half4 fs():SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            float4 vs(A i):SV_POSITION { return TransformObjectToHClip(i.v.xyz); }
            half4 fs(float4 p:SV_POSITION):SV_Target { return p.z; }
            ENDHLSL
        }
    }
}
