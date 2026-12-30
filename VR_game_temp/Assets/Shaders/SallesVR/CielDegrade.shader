// Ciel en dégradé (repris du monde Blender : rampe de couleurs selon la hauteur, t = dir.y * 0,5 + 0,5),
// étoiles en option. Un seul calcul par pixel, pas de texture : léger sur Quest 2. Compatible stéréo
// (single-pass instanced). Sert aussi de source à la lumière ambiante et aux réflexions précalculées.
Shader "SallesVR/CielDegrade"
{
    Properties
    {
        _Couleur0 ("Couleur 0", Color) = (0.35, 0.33, 0.30, 1)
        _Couleur1 ("Couleur 1", Color) = (0.75, 0.80, 0.88, 1)
        _Couleur2 ("Couleur 2", Color) = (0.30, 0.45, 0.75, 1)
        _Couleur3 ("Couleur 3", Color) = (0.30, 0.45, 0.75, 1)
        _Positions ("Positions des couleurs (0 = nadir, 0,5 = horizon, 1 = zénith)", Vector) = (0.45, 0.5, 0.8, 1)
        _Force ("Force", Float) = 1
        _Etoiles ("Étoiles", Range(0, 2)) = 0
    }
    SubShader
    {
        Tags { "Queue" = "Background" "RenderType" = "Background" "PreviewType" = "Skybox" "RenderPipeline" = "UniversalPipeline" }
        Cull Off
        ZWrite Off

        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Couleur0, _Couleur1, _Couleur2, _Couleur3;
                float4 _Positions;
                half _Force, _Etoiles;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 dir : TEXCOORD0;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.dir = v.positionOS.xyz;
                return o;
            }

            half3 Degrade(float t)
            {
                half3 c = _Couleur0.rgb;
                c = lerp(c, _Couleur1.rgb, saturate((t - _Positions.x) / max(_Positions.y - _Positions.x, 1e-4)));
                c = lerp(c, _Couleur2.rgb, saturate((t - _Positions.y) / max(_Positions.z - _Positions.y, 1e-4)));
                c = lerp(c, _Couleur3.rgb, saturate((t - _Positions.z) / max(_Positions.w - _Positions.z, 1e-4)));
                return c;
            }

            half4 frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 d = normalize(i.dir);
                half3 c = Degrade(d.y * 0.5 + 0.5) * _Force;
                if (_Etoiles > 0)
                {
                    float3 q = floor(d * 280.0);
                    float h = frac(sin(dot(q, float3(12.9898, 78.233, 45.164))) * 43758.5453);
                    float eclat = frac(h * 91.17);
                    c += step(0.9975, h) * saturate(d.y * 4.0) * (0.35 + 0.65 * eclat) * _Etoiles;
                }
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
