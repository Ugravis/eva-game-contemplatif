// Lumiere sans matiere : rais, colonne de charge des teleporteurs, ecran de fondu.
Shader "EVA/Lueur"
{
    Properties
    {
        [HDR] _Couleur("Couleur", Color) = (1,1,1,1)
        _Intensite("Intensite", Range(0,1)) = 1
        [ToggleUI] _AlphaSommet("Opacite = couleur de sommet", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _Melange("Melange (1 additif, 10 transparent)", Float) = 10
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest("Test de profondeur", Float) = 4
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha [_Melange]
            ZWrite Off ZTest [_ZTest] Cull Off
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Couleur; half _Intensite, _AlphaSommet, _Melange, _ZTest;
            CBUFFER_END
            struct Entree { float4 pos : POSITION; half4 couleur : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; half a : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                s.pos = TransformObjectToHClip(e.pos.xyz);
                half g = dot(e.couleur.rgb, half3(0.2126h, 0.7152h, 0.0722h)); g = g * (g * (g * 0.305306011h + 0.682171111h) + 0.012522878h);
                s.a = lerp(1, g, _AlphaSommet) * _Intensite; return s;
            }
            half4 Pixel(Sortie s) : SV_Target { return half4(_Couleur.rgb, saturate(s.a) * _Couleur.a); }
            ENDHLSL
        }
    }
}
