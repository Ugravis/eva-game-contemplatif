// Scene 3 : la lumiere autour de la planete brisee. Un halo derriere elle, une gerbe devant l'impact, et des ondes qui s'en vont, l'une apres l'autre, sans jamais battre vite.
Shader "EVA/Planete Energie"
{
    Properties { _Force("Force", Range(0,2)) = 1 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half _Force;
            CBUFFER_END
            float4 _PlaneteInstant;
            struct Entree { float4 pos : POSITION; float3 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float3 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Sortie Sommet(Entree e) { Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s); s.pos = TransformObjectToHClip(e.pos.xyz); s.uv = e.uv; return s; }
            half Rais(float2 p, float t) { float a = atan2(p.y, p.x); return saturate(.5 + .25 * sin(a * 7 + t * .11) + .25 * sin(a * 12 - t * .07 + 1.3) + .2 * sin(a * 19 + t * .05)); }
            half4 Pixel(Sortie s) : SV_Target
            {
                float t = _Time.y; float2 p = s.uv.xy, q = p - float2(.06, -.16); float r = length(p), d = length(q); half3 c;
                if (s.uv.z < .5)
                {
                    half bord = saturate((2.45 - r) * .8); half k = exp(-max(0, r - 1) * 5.5); c = half3(.075, .10, .30) * k;
                    float2 h = p - float2(.34, 1.02); c += half3(.30, .13, .80) * exp(-dot(h, h) * 3.2) * (.35 + .65 * Rais(q, t)) * .75;      // la ou la faille atteint le bord
                    float o = frac(t / 17) * 2.6 - .2; c += half3(.20, .10, .55) * saturate(1 - abs(d - o * 1.15) * 9) * exp(-o * .9) * .8; c += half3(.55, .32, 1.1) * saturate(1 - abs(d - (1 - _PlaneteInstant.w) * 3.2) * 5) * _PlaneteInstant.w * 1.6; c *= bord;
                }
                else { half f = saturate(1 - d / .84); c = half3(.55, .30, 1) * (exp(-d * d * 34) * .8 + exp(-d * d * 7) * .30 * (.4 + Rais(q, t))) * f; }
                return half4(c * _Force * lerp(1, .12 + 1.5 * _PlaneteInstant.y * _PlaneteInstant.y, _PlaneteInstant.z), 1);
            }
            ENDHLSL
        }
    }
}
