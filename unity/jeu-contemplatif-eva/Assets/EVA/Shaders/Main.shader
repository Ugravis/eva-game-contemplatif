// Mains du joueur : blanc un peu transparent. Une premiere passe ecrit la profondeur seule,
// pour que les doigts caches ne se voient pas a travers la main.
Shader "EVA/Main"
{
    Properties
    {
        _Couleur("Couleur", Color) = (0.95,0.96,1,1)
        _Opacite("Opacite", Range(0,1)) = 0.55
        _Bord("Opacite du contour", Range(0,1)) = 0.9
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "IgnoreProjector"="True" }
        HLSLINCLUDE
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "Capsule.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _Couleur; half _Opacite, _Bord;
        CBUFFER_END
        struct Entree { float4 pos : POSITION; float3 normale : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct Sortie { float4 pos : SV_POSITION; float3 monde : TEXCOORD0; half3 normale : TEXCOORD1; half3 lumiere : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        Sortie Sommet(Entree e)
        {
            Sortie s = (Sortie)0; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
            s.monde = TransformObjectToWorld(e.pos.xyz); s.pos = TransformWorldToHClip(s.monde); s.normale = TransformObjectToWorldNormal(e.normale);
            // Moitie lumiere du lieu, moitie clarte propre : la main reste blanche partout, sans briller dans le noir.
            half3 lieu = min(max(0, SampleSH(s.normale)), 1.2h) * 0.5h + 0.3h + 0.12h * s.normale.y;
            s.lumiere = lieu * (1 - 0.75h * _CapsuleReglage.x) + LueurRouge(s.monde, s.normale) * 0.6h; return s;
        }
        ENDHLSL
        Pass
        {
            Name "Profondeur"
            Tags { "LightMode"="SRPDefaultUnlit" }
            ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            half4 Pixel(Sortie s) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "Couleur"
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off ZTest LEqual
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            half4 Pixel(Sortie s) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(s);
                half b = 1 - saturate(dot(normalize(s.normale), GetWorldSpaceNormalizeViewDir(s.monde))); b *= b;
                return half4(_Couleur.rgb * s.lumiere * (1 + 0.35h * b), lerp(_Opacite, _Bord, b));
            }
            ENDHLSL
        }
    }
}
