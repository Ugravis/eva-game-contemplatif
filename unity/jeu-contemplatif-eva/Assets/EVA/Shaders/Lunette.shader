// Vue dans une longue-vue : un rond net, le reste noir. Le verre grossit le milieu, separe un peu les couleurs au bord et s'assombrit vers le tour.
// Plan carre de 16 m, pose a 2 m des yeux. Tout est calcule en tangentes d'angle : centre (0,0), bord du rond a _Rayon.
Shader "EVA/Lunette"
{
    Properties
    {
        _Image("Image de la seconde camera", 2D) = "black" {}
        _Part("Ouverture, de 0 a 1", Range(0,1)) = 1
        _Rayon("Rayon du rond, en tangente d'angle", Float) = .47
        _Bombe("Courbure du verre", Range(0,.5)) = .20
        _Couleurs("Ecart des couleurs au bord", Range(0,.03)) = .010
        _Decentre("Oeil decale du tube (xy, en part du rayon)", Vector) = (0,0,0,0)
        _Laiton("Bague", Color) = (.30,.19,.09,1)
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "IgnoreProjector"="True" }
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
            TEXTURE2D(_Image); SAMPLER(sampler_Image);
            CBUFFER_START(UnityPerMaterial)
                float4 _Decentre; half4 _Laiton; float _Rayon; half _Part, _Bombe, _Couleurs;
            CBUFFER_END
            struct Entree { float4 pos : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float2 t : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                s.pos = TransformObjectToHClip(e.pos.xyz); s.t = e.pos.xy * .5; return s;
            }
            half4 Pixel(Sortie s) : SV_Target
            {
                float R = _Rayon * lerp(.55, 1, smoothstep(0, 1, _Part)); float2 p = s.t / R; float r2 = dot(p, p), r = sqrt(r2), n = fwidth(r) + 1e-4;
                float f = 1 - _Bombe + _Bombe * r2, e = _Couleurs * r2 * r2;
                half3 c = half3(SAMPLE_TEXTURE2D(_Image, sampler_Image, .5 + .5 * p * f * (1 + e)).r, SAMPLE_TEXTURE2D(_Image, sampler_Image, .5 + .5 * p * f).g, SAMPLE_TEXTURE2D(_Image, sampler_Image, .5 + .5 * p * f * (1 - e)).b);
                c *= 1 - .50 * smoothstep(.55, 1, r);                                    // le tour recoit moins de lumiere
                c *= 1 - smoothstep(.86, 1.06, length(p + _Decentre.xy));                // l'oeil n'est plus dans l'axe : un croissant d'ombre
                c += half3(.50, .42, .72) * .07 * smoothstep(.10, 0, abs(length(p - float2(.10, -.12)) - .86)) * smoothstep(.1, .9, p.y - p.x);      // reflet du verre
                half dedans = 1 - smoothstep(1 - n, 1 + n, r);
                half bague = smoothstep(1 - n, 1 + n, r) * (1 - smoothstep(1.045 - n, 1.045 + n, r)); half jour = .35 + .65 * saturate(dot(normalize(p + 1e-5), float2(-.5, .86)));
                return half4(c * dedans + _Laiton.rgb * jour * bague, _Part);
            }
            ENDHLSL
        }
    }
}
