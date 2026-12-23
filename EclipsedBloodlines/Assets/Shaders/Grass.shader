Shader "EB/Grass"
{
    // Blades live in a small patch mesh; the vertex shader plants them on the height map,
    // culls them by density and bends them with wind and the player's footsteps.
    Properties { _Height("Blade height", Float) = .55  _Width("Blade width", Float) = .045 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+10" }
        Cull Off
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "EB.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float _Height,_Width;
            CBUFFER_END
            struct A { float4 v:POSITION; float4 c:COLOR; float2 uv:TEXCOORD0; float2 k:TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID }; // v.xz root, uv=(side,t), k=(angle,random)
            struct V2 { float4 p:SV_POSITION; float3 ws:TEXCOORD0; float3 n:TEXCOORD1; float3 c:TEXCOORD2; float t:TEXCOORD3; };
            V2 vert(A i)
            {
                V2 o; UNITY_SETUP_INSTANCE_ID(i); float3 r=TransformObjectToWorld(i.v.xyz); float2 uv=(r.xz-_EBWorld.xy)*_EBWorld.z;
                float4 h=SAMPLE_TEXTURE2D_LOD(_EBHeightMap,sampler_EBHeightMap,uv,0); r.y=h.r*_EBWorld.w-64; float e=1.5*_EBWorld.z;
                float hx=SAMPLE_TEXTURE2D_LOD(_EBHeightMap,sampler_EBHeightMap,uv+float2(e,0),0).r-h.r,hz=SAMPLE_TEXTURE2D_LOD(_EBHeightMap,sampler_EBHeightMap,uv+float2(0,e),0).r-h.r;
                float3 gn=normalize(float3(-hx*_EBWorld.w,1.5,-hz*_EBWorld.w));
                float rnd=i.k.y, clump=EBNoise(r.xz*.09).g; float keep=step(rnd*.95+.02,h.g*(.55+clump*.75)); float dist=distance(r,_WorldSpaceCameraPos);
                float H=_Height*(.45+.75*frac(rnd*17.3))*(.55+clump*.95)*saturate(h.g*1.6)*keep*saturate((62-dist)*.1); float t=i.uv.y; float W=_Width*(1+dist*.028)*keep;
                float3 side=float3(cos(i.k.x),0,sin(i.k.x)),fw=float3(-side.z,0,side.x); float bend=.35+.5*frac(rnd*7.7);
                float3 p=r+side*i.uv.x*W*(1-t*t*.92)+float3(0,H*t,0)+fw*bend*H*t*t*.7; p+=EBWindOffset(r,t*t*H*1.7);
                float3 d=r-_EBPlayer.xyz; float pd=length(d.xz); float push=saturate(1-pd/_EBPlayer.w)*step(abs(d.y),1.6); p.xz+=normalize(d.xz+.001)*push*t*H*.8; p.y-=push*t*H*.55;
                o.ws=p; o.p=TransformWorldToHClip(p); o.n=normalize(gn+fw*.25+side*i.uv.x*.3); float3 base=EBGroundColor(r.xz)*.86; float3 tip=lerp(base*1.25,_EBGrassTip.rgb,.35+.4*frac(rnd*31.7)); o.c=lerp(base,tip,t*t*.9+.1*t); o.t=t; return o;
            }
            half4 frag(V2 i):SV_Target
            {
                float3 V=GetWorldSpaceNormalizeViewDir(i.ws); float lit; float3 L=EBLight(normalize(i.n),i.ws,V,.4,.35,.62+.38*i.t,lit);
                float back=pow(saturate(dot(-V,_MainLightPosition.xyz)*.5+.5),4)*lit*i.t; float3 c=i.c*L+i.c*back*_MainLightColor.rgb*.8; return half4(EBFog(c,i.ws),1);
            }
            ENDHLSL
        }
    }
}
