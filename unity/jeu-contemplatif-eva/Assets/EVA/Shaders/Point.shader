// Point d'interaction : point blanc dans un anneau ouvert, qui se referme a portee de main. Dessine sans image,
// pour rester net a toute distance. Sommets : uv de -1 a 1, opacite dans l'alpha, fermeture dans uv.z.
Shader "EVA/Point"
{
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+50" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off ZTest LEqual Cull Off
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct Entree { float4 pos : POSITION; float3 uv : TEXCOORD0; half4 couleur : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float3 uv : TEXCOORD0; half a : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                s.pos = TransformObjectToHClip(e.pos.xyz); s.uv = e.uv; s.a = e.couleur.a; return s;
            }
            half4 Pixel(Sortie s) : SV_Target
            {
                float r = length(s.uv.xy), n = fwidth(r) * .75 + .01;
                half rond = 1 - smoothstep(.20 - n, .20 + n, r);
                half anneau = 1 - smoothstep(.075 - n, .075 + n, abs(r - .66));
                // Ouverture en haut a droite, de 100 degres a rien.
                float ecart = acos(clamp(dot(s.uv.xy / max(r, 1e-4), float2(.7071, .7071)), -1, 1)), ouvert = (1 - s.uv.z) * .87;
                anneau *= smoothstep(ouvert - n, ouvert + n, ecart + (s.uv.z > .99 ? 1 : 0));
                half trait = max(rond, anneau), halo = .38 * (1 - smoothstep(.55, 1, r));      // halo sombre : lisible aussi sur la pierre claire
                half a = max(trait, halo);
                return half4((trait / max(a, 1e-3)).xxx, a * s.a);
            }
            ENDHLSL
        }
    }
}
