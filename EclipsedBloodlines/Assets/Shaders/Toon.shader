Shader "EB/Toon"
{
    // Characters: vertex colour r = palette slot / 31, g = painted shade, b = gradient along the part. Palette row 0 colour, row 1 (spec, gloss, emission, sheen).
    Properties
    {
        _Pal("Palette", 2D) = "white" {} _Face("Face atlas", 2D) = "black" {} _Marks("Marks", 2D) = "black" {} _Pat("Patterns", 2DArray) = "grey" {}
        [HDR]_EyeCol("Eye", Color) = (.4,.2,.9,1) _InkCol("Ink", Color) = (.12,.07,.14,1) [HDR]_MarkCol("Mark", Color) = (1,0,0,0)
        _FaceCell("Face cell x, blink, slit, eye glow", Vector) = (0,0,0,0) _MarkCell("Mark cell", Float) = 0 _FaceDir("Face forward", Vector) = (0,0,1,0)
        _Outline("Outline width", Float) = 1 [HDR]_Rim("Rim", Color) = (.6,.8,1,1) [HDR]_Hit("Hit flash", Color) = (0,0,0,0) _Dissolve("Dissolve", Range(0,1)) = 0 [HDR]_Edge("Dissolve edge", Color) = (2,1,4,1) _Fade("Ghost", Range(0,1)) = 0 [HDR]_Crack("Cracks", Color) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "EB.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float3 Neut(float3 c,float k){ return lerp(c,dot(c,float3(.35,.45,.2)).xxx,k); }
        float4 _EyeCol,_InkCol,_MarkCol,_FaceCell,_FaceDir,_Rim,_Hit,_Edge,_Crack,_Pal_TexelSize; float _MarkCell,_Outline,_Dissolve,_Fade;
        CBUFFER_END
        TEXTURE2D(_Pal); SAMPLER(sampler_Pal); TEXTURE2D(_Face); SAMPLER(sampler_Face); TEXTURE2D(_Marks); SAMPLER(sampler_Marks); TEXTURE2D_ARRAY(_Pat); SAMPLER(sampler_Pat);
        struct A { float4 v:POSITION; float3 n:NORMAL; float4 c:COLOR; float2 uv:TEXCOORD0; };
        struct V2 { float4 p:SV_POSITION; float3 ws:TEXCOORD0; float3 n:TEXCOORD1; float2 uv:TEXCOORD2; nointerpolation float slot:TEXCOORD3; nointerpolation float pat:TEXCOORD5; float2 sh:TEXCOORD4; };
        float4 Pal(float s,float row){ return SAMPLE_TEXTURE2D_LOD(_Pal,sampler_Pal,float2((s+.5)/32,row),0); }
        void Diss(float3 ws,float4 sp){ if(_Dissolve>0) clip(EBNoise(ws.xz*.9+ws.y*.7).r*.7+EBNoise(ws.xy*2.3).g*.3-_Dissolve*1.02+.01); if(_Fade>0){ uint2 q=uint2(sp.xy)%4; float b[16]={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5}; clip(1-_Fade-(b[q.y*4+q.x]+.5)/16); } }
        ENDHLSL
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            V2 vert(A i){ V2 o; o.ws=TransformObjectToWorld(i.v.xyz); o.p=TransformWorldToHClip(o.ws); o.n=TransformObjectToWorldNormal(i.n); o.uv=i.uv; o.slot=round(i.c.r*31); o.sh=float2(i.c.g/.8,i.c.b); o.pat=round((1-i.c.a)*31); return o; }
            half4 frag(V2 i):SV_Target
            {
                Diss(i.ws,i.p); float s=i.slot; float4 base=Pal(s,.25), mt=Pal(s,.75); float3 N=normalize(i.n),V=GetWorldSpaceNormalizeViewDir(i.ws); bool face=s>23.5&&s<24.5; bool skin=face||s<1.5; bool hair=abs(s-2.5)<.6||abs(s-14.5)<.6;
                float3 al=base.rgb; al=lerp(dot(al,float3(.3,.59,.11)).xxx,al,s==12||s==19?1:(skin?.80:.80)); float shade=saturate(i.sh.x), ao=lerp(1,shade,skin?.55:.8); float glow=mt.b; float eye=0;
                // garments: hem gradient and a faint woven texture
                if(abs(s-5)<1.6||abs(s-4)<.6){ float w=EBNoise(i.uv*float2(.9,.35)).b; al*=.93+.14*w; }
                // painted pattern: accent dye, light and dark, gold thread
                if(i.pat>.5){ float4 t=SAMPLE_TEXTURE2D_ARRAY_BIAS(_Pat,sampler_Pat,i.uv,i.pat,-.5); if(i.pat<8.5&&(i.uv.y>1||i.uv.y<0)) t=float4(0,.502,0,1); bool hard=s==23||s==8; float as=hard||s==10?22:(s==6?4:6); al*=lerp(1,t.g*2,hard?.9:.75); al=lerp(al,Pal(as,.25).rgb*(.8+t.g*.4),t.r*.92); al=lerp(al,Pal(9,.25).rgb,t.b); mt=lerp(mt,Pal(9,.75),t.b); }
                if(skin&&!face) al*=lerp(float3(.70,.55,.58),1,smoothstep(.30,.82,shade));
                if(face)
                {
                    if(i.uv.x>0&&i.uv.x<1&&i.uv.y>0&&i.uv.y<1)
                    {
                        float2 q=clamp(i.uv,.004,.996); float4 f=SAMPLE_TEXTURE2D_BIAS(_Face,sampler_Face,float2((fmod(_FaceCell.x,8)+q.x)/8,(q.y+(_FaceCell.y>.5?0:1)+(_FaceCell.x>7.5?0:2))*.25),-.6); float mk=SAMPLE_TEXTURE2D(_Marks,sampler_Marks,float2((fmod(_MarkCell,4)+q.x)/4,(q.y+1-floor(_MarkCell/4))*.5)).r;
                        al=lerp(al,_MarkCol.rgb,mk*_MarkCol.a); glow+=mk*max(0,_MarkCol.a-1); float bl=saturate(f.a*2)*step(f.a,.5); al=lerp(al,al*float3(1.05,.68,.68),bl*.85); al*=lerp(1,float3(.74,.52,.52),saturate(f.r*2.5));
                        float white=f.b*(1-saturate(f.g*4)); al=lerp(al,lerp(float3(.96,.95,.97),_EyeCol.rgb*.25+.02,_FaceCell.w*.6),white); float ir=saturate(f.g*6); float hl=ir*saturate(f.b*2-1);
                        float3 e=_EyeCol.rgb*(f.g*f.g*1.35+.05); if(_FaceCell.z>.5){ float2 c=float2(abs(q.x-.5)-.180,q.y-.602); e*=1-.92*smoothstep(1,.5,length(c*float2(95,19))); } al=lerp(al,e,ir*(1-hl)); eye=ir*(1-hl); al=lerp(al,1,hl);
                        float ink=saturate((f.r-.4)*1.67); if(_FaceCell.z>.5) ink*=1-ir*.75; al=lerp(al,lerp(_InkCol.rgb,Pal(2,.25).rgb*.3,step(.66,q.y)*.7),ink); eye*=1-ink;
                    }
                    N=normalize(lerp(N,_FaceDir.xyz,.32)+float3(0,.10,0));
                }
                float4 sc=TransformWorldToShadowCoord(i.ws); Light m=GetMainLight(sc); float nl=dot(N,m.direction); float sha=lerp(1,m.shadowAttenuation,face?.7:1); if(skin) m.color=lerp(m.color,dot(m.color,float3(.3,.5,.2)).xxx*float3(1.04,.99,1.0),.7);
                float r=smoothstep(-.10,.24,nl+(shade-.8)*.45)*sha; float r2=smoothstep(.35,.62,nl)*sha; float3 st=skin?float3(1.06,.70,.72):float3(.80,.75,.90);
                float3 c=al*(m.color*(.70*r+.13*r2)+Neut(_EBShadowTint.rgb,skin?.75:.35)*st*(1-r)*.95+Neut(EBAmbient(N),skin?.8:.4)*lerp(st,1,.35)*(skin?.84:.88)+(skin?.035:.03))*ao;
                if(skin){ float lm=max(c.r,max(c.g,c.b)); c*=lm>.52?(.52+(lm-.52)*.42)/lm:1; } float3 H=normalize(V+m.direction+float3(0,.25,0)); float nh=saturate(dot(N,H)); float sp=smoothstep(.45,.62,pow(nh,mt.g*64+1))*mt.r; c+=sp*lerp(al,1,.4)*m.color*(.25+.6*r);
                if(mt.a>.01){ float3 R=reflect(-V,N); float b=smoothstep(-.1,.75,R.y)+.35*smoothstep(-.4,-.7,R.y); c=lerp(c,c*(.55+.95*b)+al*b*EBAmbient(R)*.8,mt.a); }
                if(hair){ float band=i.sh.y; float vh=V.y*.12; float h=smoothstep(.10,.0,abs(band-.30-vh-.03*sin(i.uv.x*40)))*.42; c+=h*(al*.8+.12)*(m.color*.5*r+EBAmbient(N)); }
                #ifdef _ADDITIONAL_LIGHTS
                uint n=GetAdditionalLightsCount(); for(uint k=0;k<n;k++){ Light l=GetAdditionalLight(k,i.ws); c+=al*l.color*l.distanceAttenuation*smoothstep(-.1,.45,dot(N,l.direction))*.7; }
                #endif
                float fr=1-saturate(dot(normalize(i.n),V)); float rim=smoothstep(.62,.86,fr)*(.35+.65*saturate(nl*.7+.5)); c+=rim*_Rim.rgb*(.16+.35*al)*(face?.4:1);
                c+=al*glow*(1+.18*sin(_Time.y*3+i.ws.y*4)); c+=_EyeCol.rgb*eye*_FaceCell.w; if(_Crack.a>.01&&!skin&&!hair){ float2 k=i.uv*float2(.42,.3); float a=EBNoise(k).r+.16*(EBNoise(k*3.1).g-.5), v=abs(a-.5); float w=.008+.016*_Crack.a; c=lerp(c,c*.35,smoothstep(w*3,w,v)*_Crack.a); c+=_Crack.rgb*smoothstep(w,w*.25,v)*smoothstep(.62-.5*_Crack.a,.72-.5*_Crack.a,EBNoise(k*.37+3).b)*(.8+.25*sin(_Time.y*2.4+i.ws.y*5)); } c=lerp(c,_Hit.rgb*(.55+.6*fr),_Hit.a);
                if(_Dissolve>0){ float d=EBNoise(i.ws.xz*.9+i.ws.y*.7).r*.7+EBNoise(i.ws.xy*2.3).g*.3-_Dissolve*1.02+.01; c+=_Edge.rgb*smoothstep(.07,0,d); }
                return half4(EBFog(c,i.ws),1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "Outline" Tags { "LightMode"="SRPDefaultUnlit" } Cull Front
            HLSLPROGRAM
            #pragma vertex vo
            #pragma fragment fo
            V2 vo(A i){ V2 o; o.ws=TransformObjectToWorld(i.v.xyz); o.n=TransformObjectToWorldNormal(i.n); float d=distance(o.ws,_WorldSpaceCameraPos); o.slot=round(i.c.r*31); float w=.0016*clamp(d*.42,.55,3.2)*_Outline*((o.slot>11.5&&o.slot<12.5)||o.slot==19?.2:1); o.ws+=o.n*w; o.p=TransformWorldToHClip(o.ws); float4 bk=TransformWorldToHClip(o.ws+normalize(o.ws-_WorldSpaceCameraPos)*(.018+w*2)); o.p.z=bk.z/bk.w*o.p.w; o.uv=0; o.sh=0; o.pat=0; return o; }
            half4 fo(V2 i):SV_Target { Diss(i.ws,i.p); float3 b=Pal(i.slot,.25).rgb; float g=Pal(i.slot,.75).b; float3 c=b*b*.22*float3(.9,.75,1)+.006; if(i.slot<1.5||i.slot>23.5) c=b*float3(.36,.16,.16); c=lerp(c,b*1.2,saturate(g)); c=lerp(c,_Hit.rgb*.6,_Hit.a); return half4(EBFog(c*(EBAmbient(float3(0,0,1))+.55),i.ws),1); }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            V2 vs(A i){ V2 o=(V2)0; o.ws=TransformObjectToWorld(i.v.xyz); o.p=EBShadowClip(o.ws,TransformObjectToWorldNormal(i.n)); return o; }
            half4 fs(V2 i):SV_Target { if(_Dissolve>0) Diss(i.ws,i.p); return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex vs
            #pragma fragment fs
            V2 vs(A i){ V2 o=(V2)0; o.ws=TransformObjectToWorld(i.v.xyz); o.p=TransformWorldToHClip(o.ws); return o; }
            half4 fs(V2 i):SV_Target { Diss(i.ws,i.p); return i.p.z; }
            ENDHLSL
        }
    }
}
