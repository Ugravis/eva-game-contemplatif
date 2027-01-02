// Ecran colle devant les yeux : fondu au noir, paupieres et voile du reveil. Aucun flou, trop couteux sur le casque.
Shader "EVA/Paupieres"
{
    Properties
    {
        _Couleur("Couleur", Color) = (0.012,0.003,0.03,1)
        _Intensite("Fondu", Range(0,1)) = 1
        _Ouverture("Ouverture des paupieres", Range(0,1)) = 1
        _Voile("Voile au bord", Range(0,1)) = 0
        _Blanc("Eblouissement", Range(0,1)) = 0
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Overlay" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off ZTest Always Cull Off
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _Couleur; half _Intensite, _Ouverture, _Voile, _Blanc;
            CBUFFER_END
            struct Entree { float4 pos : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float2 p : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                s.pos = TransformObjectToHClip(e.pos.xyz); s.p = (e.uv - 0.5) * 10; return s;      // 1,2 m de large a 12 cm : p est la tangente de l'angle
            }
            half4 Pixel(Sortie s) : SV_Target
            {
                half o = _Ouverture * 1.7h, bord = o - 0.28h * _Ouverture * (half)min(s.p.x * s.p.x, 2.0);      // plus fermees sur les cotes
                half ferme = _Ouverture >= 0.999h ? 0 : _Ouverture <= 0.002h ? 1 : smoothstep(bord - 0.26h * saturate(_Ouverture * 6), bord + 0.02h, abs((half)s.p.y));
                half voile = _Voile * smoothstep(0.15h, 1.15h, length(half2(s.p)));
                half noir = 1 - (1 - _Intensite) * (1 - ferme) * (1 - voile), a = 1 - (1 - noir) * (1 - _Blanc);
                return half4(lerp(half3(0.86h, 0.82h, 0.92h), _Couleur.rgb, noir / max(a, 0.001h)), a);      // un blanc adouci ; le noir passe devant
            }
            ENDHLSL
        }
    }
}
