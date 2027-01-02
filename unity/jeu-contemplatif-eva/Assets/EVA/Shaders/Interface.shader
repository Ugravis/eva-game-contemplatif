// Image plate sans lumiere : panneau des figures, portraits, signes, et fresques qui s'eclairent.
Shader "EVA/Interface"
{
    Properties
    {
        _Image("Image", 2D) = "white" {}
        [Toggle(_DISQUE)] _Decoupe("Decouper en disque", Float) = 0
        _Disque("Disque : centre (xy), rayon (z), en part du rectangle", Vector) = (.5,.5,.5,0)
        [HDR] _Couleur("Couleur", Color) = (1,1,1,1)
        [Enum(UnityEngine.Rendering.BlendMode)] _Melange("Melange (1 additif, 10 transparent)", Float) = 10
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest("Test de profondeur (8 : par-dessus tout)", Float) = 8
        [Enum(UnityEngine.Rendering.CompareFunction)] _Pochoir("Derriere le livre tenu (6 : oui, 8 : non)", Float) = 8
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha [_Melange]
            ZWrite Off ZTest [_ZTest] Cull Off
            Stencil { Ref 1 Comp [_Pochoir] }      // 1 : pixels du livre tenu en main
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma multi_compile_instancing
            #pragma shader_feature_local_fragment _DISQUE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Image); SAMPLER(sampler_Image);
            CBUFFER_START(UnityPerMaterial)
                float4 _Image_ST, _Disque; half4 _Couleur; half _Melange, _ZTest, _Decoupe, _Pochoir;
            CBUFFER_END
            struct Entree { float4 pos : POSITION; float2 uv : TEXCOORD0; half4 couleur : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 couleur : TEXCOORD1; float2 place : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                s.pos = TransformObjectToHClip(e.pos.xyz); s.uv = TRANSFORM_TEX(e.uv, _Image); s.couleur = e.couleur * _Couleur; s.place = e.uv; return s;
            }
            half4 Pixel(Sortie s) : SV_Target
            {
                half4 c = SAMPLE_TEXTURE2D(_Image, sampler_Image, s.uv) * s.couleur;
                #ifdef _DISQUE
                float d = length(s.place - _Disque.xy) - _Disque.z, n = fwidth(d) * .75 + 1e-5; c.a *= 1 - smoothstep(-n, n, d);
                #endif
                return c;
            }
            ENDHLSL
        }
    }
}
