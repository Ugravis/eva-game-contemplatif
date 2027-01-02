// Bulle d'action : plaque de nuit a bords nets, petite planete qui porte l'icone du geste, et un fil du milieu de la plaque jusqu'a l'objet. Un seul appel, par-dessus le decor.
Shader "EVA/Bulle"
{
    Properties
    {
        _Image("Planetes et icones, 4 x 4 cases", 2D) = "white" {}
        _Taille("Demi-taille de la plaque (xy), case de l'icone (zw)", Vector) = (.1,.02,0,0)
        _Astre("Planete : centre (xy), rayon (z), part chargee (w, 1 : toute)", Vector) = (-.08,0,.027,1)
        _Fil("Bout du fil (xy), 1 s'il y en a un (z)", Vector) = (0,0,0,0)
        _Cadre("Rectangle dessine : bas gauche, haut droite", Vector) = (-.1,-.02,.1,.02)
        _Opacite("Opacite", Float) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off ZTest Always Cull Off
            Stencil { Ref 1 Comp NotEqual }      // le livre tenu passe devant
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Image); SAMPLER(sampler_Image);
            CBUFFER_START(UnityPerMaterial)
                float4 _Taille, _Astre, _Fil, _Cadre; float _Opacite;
            CBUFFER_END
            struct Entree { float4 pos : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float2 p : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                s.p = lerp(_Cadre.xy, _Cadre.zw, e.uv); s.pos = TransformObjectToHClip(float3(s.p, 0)); return s;
            }
            half4 Poser(half4 dessous, half3 c, half a) { return half4(c * a, a) + dessous * (1 - a); }
            half4 Pixel(Sortie s) : SV_Target
            {
                float n = length(fwidth(s.p)) * .5 + 1e-5; half4 r = 0;
                // Fil, du milieu du bord bas de la plaque jusqu'a l'objet, et son point, avec un bord sombre pour tenir sur tout fond.
                float2 a = s.p - _Astre.xy, m = s.p + float2(0, _Taille.y), b = _Fil.xy + float2(0, _Taille.y); float f = length(m - b * saturate(dot(m, b) / max(dot(b, b), 1e-6))), t = length(s.p - _Fil.xy);
                f = min(f - .0010, t - .0046); half z = step(.5, _Fil.z); half3 or_ = half3(.80, .58, .31);
                r = Poser(r, half3(.006, .003, .02), z * .65 * (1 - smoothstep(.0012 - n, .0012 + n, f))); r = Poser(r, lerp(or_, half3(1, .97, .90), 1 - smoothstep(.0020 - n, .0020 + n, t)), z * (1 - smoothstep(-n, n, f)));
                float2 q = abs(s.p) - _Taille.xy + _Taille.y; float d = length(max(q, 0)) + min(max(q.x, q.y), 0) - _Taille.y;
                r = Poser(r, half3(.010, .0045, .042), .97 * (1 - smoothstep(-n, n, d)));
                // La planete occupe .94 de sa case.
                float2 g = a / (_Astre.z * 2 / .94) + .5; half4 i = SAMPLE_TEXTURE2D(_Image, sampler_Image, (float2(_Taille.z, 3 - _Taille.w) + saturate(g)) * .25); i.a *= step(length(a), _Astre.z * 1.05);
                i.rgb *= lerp(.22, 1, smoothstep(-n, n, _Astre.w * _Astre.z * 2.1 - _Astre.z - a.y)); r = Poser(r, i.rgb, i.a);
                return r * _Opacite;
            }
            ENDHLSL
        }
    }
}
