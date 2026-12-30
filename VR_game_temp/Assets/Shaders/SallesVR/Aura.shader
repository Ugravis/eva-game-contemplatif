// Effets lumineux additifs (auras, faisceaux, hologrammes, dalles de passage) : une couleur qui s'ajoute,
// plus forte sur les bords (fresnel), sans lumière ni texture ni écriture de profondeur. Compatible stéréo.
// _Remplissage (0 à 1) renforce la lueur : utilisé par les dalles pendant l'attente du joueur.
Shader "SallesVR/Aura"
{
    Properties
    {
        [HDR] _Couleur ("Couleur", Color) = (0.35, 0.85, 1, 1)
        _Fresnel ("Bords (fresnel)", Range(0, 1)) = 0.5
        _Remplissage ("Remplissage", Range(0, 1)) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" "RenderPipeline" = "UniversalPipeline" }
        Blend One One
        ZWrite Off
        Cull Off

        Pass
        {
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Couleur;
                half _Fresnel;
                half _Remplissage;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 normalWS : TEXCOORD0;
                float3 vueWS : TEXCOORD1;
                half brouillard : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 p = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(p);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.vueWS = GetWorldSpaceViewDir(p);
                o.brouillard = ComputeFogFactor(o.positionCS.z);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half f = 1.0h - abs(dot(normalize(i.normalWS), normalize(i.vueWS)));
                half k = lerp(1.0h, saturate(f * f * 2.0h), _Fresnel) * (1.0h + _Remplissage * 2.5h);
                half3 c = _Couleur.rgb * k;
                c = MixFogColor(c, half3(0, 0, 0), i.brouillard);   // additif : s'efface dans le brouillard
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
