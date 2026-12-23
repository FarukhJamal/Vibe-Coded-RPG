Shader "EB/Particle"
{
    Properties { _Shape("0 dot 1 petal 2 ring 3 star 4 smoke 5 slash 6 disc", Float) = 0  _Add("Additive", Range(0,1)) = 1  [HDR]_Tint("Tint", Color) = (1,1,1,1) _Soft("Soft fade", Float) = .5 _ZT("ZTest", Float) = 4 _Fill("Telegraph fill", Range(0,1)) = 0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" "RenderType"="Transparent" }
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off ZTest [_ZT]
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "EB.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Tint; float _Shape,_Add,_Soft,_ZT,_Fill;
            CBUFFER_END
            struct A { float4 v:POSITION; float4 c:COLOR; float4 uv:TEXCOORD0; };
            struct V2 { float4 p:SV_POSITION; float4 c:COLOR; float2 uv:TEXCOORD0; float4 sp:TEXCOORD1; float3 ws:TEXCOORD2; };
            V2 vert(A i){ V2 o; o.ws=TransformObjectToWorld(i.v.xyz); o.p=TransformWorldToHClip(o.ws); o.c=i.c; o.uv=i.uv.xy; o.sp=ComputeScreenPos(o.p); return o; }
            half4 frag(V2 i):SV_Target
            {
                float2 q=i.uv*2-1; float r=length(q),a; float3 c=1;
                if(_Shape<.5) { a=saturate(1-r); a=a*a; a+=smoothstep(.35,.0,r)*.8; }
                else if(_Shape<1.5) { float2 k=float2(q.x*1.6,q.y); float w=smoothstep(1,.8,length(k)+.25*step(.6,q.y)*abs(q.x)); a=w; c=lerp(1,.75,saturate(-q.y)); }
                else if(_Shape<2.5) { a=smoothstep(1,.93,r)*smoothstep(.62,.93,r); }
                else if(_Shape<3.5) { float s=.045/(abs(q.x*q.y)*9+.045)*saturate(1-r); a=s+smoothstep(.3,0,r); }
                else if(_Shape<4.5) { float n=EBNoise(i.uv*.35+i.c.rg*3.1+i.ws.xz*.02).r; a=saturate(1-r)*smoothstep(.25,.75,n+saturate(.7-r)*.5); }
                else if(_Shape<5.5) { float n=EBNoise(float2(i.uv.x*.6-_Time.y*.8,i.uv.y*.35)).g; a=smoothstep(0,.12,i.uv.y)*pow(saturate(1-i.uv.y),.6)*(.55+n*.8)*smoothstep(0,.3,i.uv.x)*smoothstep(1,.92,i.uv.x); c=lerp(1,1.9,smoothstep(.1,.0,abs(i.uv.y-.1))); }
                else if(_Shape<6.5) { a=smoothstep(1,.96,r)*(.35+.65*smoothstep(.5,1,r)); }
                else if(_Shape<7.5) { float n=EBNoise(float2(i.uv.x*.5+i.ws.x*.05,i.uv.y*.3-_Time.y*1.4)).r; a=pow(saturate(1-abs(q.x)),1.6)*saturate(1-i.uv.y)*smoothstep(0,.06,i.uv.y)*(.55+n*.9); c=1+smoothstep(.35,0,abs(q.x)); a*=smoothstep(2,8,distance(i.ws,GetCameraPositionWS())); }
                else if(_Shape<8.5) { float e=max(smoothstep(.93,.985,i.uv.x),smoothstep(.97,.995,abs(i.uv.y*2-1))*step(.002,i.uv.y)*step(i.uv.y,.998)); float w=smoothstep(_Fill+.012,_Fill-.02,i.uv.x); a=.14+.30*w+.75*e+.5*smoothstep(.035,0,abs(i.uv.x-_Fill)); }
                else if(_Shape<9.5) { float n=EBNoise(float2(i.uv.x*.5+i.c.r*2,i.uv.y*.45-_Time.y*1.5)).r; float w=(1-i.uv.y*.85)*.9; a=smoothstep(w,w*.35,abs(q.x)+n*.55*i.uv.y)*smoothstep(0,.12,i.uv.y)*smoothstep(1,.5,i.uv.y+n*.4-.1); c=lerp(1.9,.8,i.uv.y); }
                else { float2 k=q+float2(0,.45); float o=length(k); float2 k2=q+float2(0,.95); float b=length(k2); a=smoothstep(1.02,.95,o)*smoothstep(1.06,1.26,b); c=lerp(1,2,smoothstep(.8,1,o)); }
                if(_Soft>0){ float d=LinearEyeDepth(SampleSceneDepth(i.sp.xy/i.sp.w),_ZBufferParams)-i.sp.w; a*=saturate(d/_Soft); }
                a=saturate(a)*i.c.a*_Tint.a; float3 col=c*i.c.rgb*_Tint.rgb; if(_Add<.5) col=EBFog(col*(_MainLightColor.rgb*.5+_EBAmbSky.rgb+.15),i.ws);
                return half4(col*a,a*(1-_Add));
            }
            ENDHLSL
        }
    }
}
