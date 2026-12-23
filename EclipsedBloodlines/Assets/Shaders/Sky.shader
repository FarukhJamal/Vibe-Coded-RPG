Shader "EB/Sky"
{
    Properties
    {
        [HDR]_Top("Zenith", Color) = (.1,.25,.5,1) [HDR]_Mid("Middle", Color) = (.2,.6,.65,1) [HDR]_Low("Horizon", Color) = (.6,.95,.8,1)
        [HDR]_Cloud("Cloud light", Color) = (1,1,.95,1) _CloudDark("Cloud shade", Color) = (.3,.5,.6,1) _Cover("Cloud cover", Range(0,1)) = .5
        [HDR]_Moon("Moon", Color) = (1,.95,.8,1) _MoonSize("Moon size", Float) = .06 _Eclipse("Eclipse", Range(0,1)) = 0 _Stars("Stars", Range(0,2)) = 0
        _MoonDir("Moon direction", Vector) = (.3,.5,.8,0) _Clouds("Clouds", 2D) = "white" {}
    }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" } Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "EB.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Top,_Mid,_Low,_Cloud,_CloudDark,_Moon,_MoonDir; float _Cover,_MoonSize,_Eclipse,_Stars;
            CBUFFER_END
            TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds);
            struct V2 { float4 p:SV_POSITION; float3 d:TEXCOORD0; };
            V2 vert(float4 v:POSITION){ V2 o; o.p=TransformObjectToHClip(v.xyz); o.d=v.xyz; return o; }
            float hash(float3 p){ p=frac(p*.3183+.1); p*=17; return frac(p.x*p.y*p.z*(p.x+p.y+p.z)); }
            half4 frag(V2 i):SV_Target
            {
                float3 d=normalize(i.d); float h=d.y; float3 c=lerp(_Low.rgb,_Mid.rgb,smoothstep(-.02,.28,h)); c=lerp(c,_Top.rgb,smoothstep(.2,.8,h));
                float3 g=floor(d*170); float st=step(.9965,hash(g))*smoothstep(.5,.1,length(frac(d*170)-.5)); c+=st*_Stars*(.5+.5*sin(_Time.y*2+hash(g+1)*30))*saturate(h*3);
                float3 m=normalize(_MoonDir.xyz); float a=acos(clamp(dot(d,m),-1,1)); float disc=smoothstep(_MoonSize,_MoonSize*.965,a); float halo=exp(-a*a/(_MoonSize*_MoonSize*9))*.55+exp(-a/(_MoonSize*5))*.22;
                float3 u=normalize(cross(float3(0,1,0),m)),v=cross(m,u); float2 mp=float2(dot(d,u),dot(d,v))/_MoonSize; float cr=EBNoise(mp*.22+.3).r; float3 moon=_Moon.rgb*(.72+.4*cr);
                float dark=smoothstep(_MoonSize*.93,_MoonSize*.9,a); float ang=atan2(mp.y,mp.x); float cor=exp(-max(0,a-_MoonSize*.9)/(_MoonSize*(.35+.35*EBNoise(float2(ang*.35,_Time.y*.01)).g)))*step(_MoonSize*.9,a);
                c+=_Moon.rgb*halo*lerp(1,.8,_Eclipse); c=lerp(c,lerp(moon,float3(.012,.006,.03),_Eclipse*dark),disc); c+=_Moon.rgb*cor*_Eclipse*2.2;
                float2 q=d.xz/(max(h,.0)+.22); float n=SAMPLE_TEXTURE2D_LOD(_Clouds,sampler_Clouds,q*.09+_Time.y*.0012,0).r,n2=SAMPLE_TEXTURE2D_LOD(_Clouds,sampler_Clouds,q*.09+.012+_Time.y*.0012,0).r,n3=SAMPLE_TEXTURE2D_LOD(_Clouds,sampler_Clouds,q*.23-_Time.y*.002,0).g;
                float k=smoothstep(1-_Cover,1.28-_Cover,n*.8+n3*.35)*smoothstep(.0,.16,h); float3 cc=lerp(_CloudDark.rgb,_Cloud.rgb,saturate((n-n2)*7+.45+halo)); c=lerp(c,cc,k*.85*(1-disc*_Eclipse));
                c=lerp(c,_EBFogColor.rgb,smoothstep(.12,-.04,h)*.9); return half4(c,1);
            }
            ENDHLSL
        }
    }
}
