// Effet d'une dalle de passage, en un seul appel de rendu : cercle de charge au sol, colonne de
// filaments en helice, anneaux qui montent et poussieres. La nature de chaque morceau est dans uv2.x
// (0 sol, 1 colonne, 2 anneau, 3 poussiere), son decalage dans uv2.y.
Shader "EVA/Teleporteur"
{
    Properties
    {
        [HDR] _Couleur("Couleur", Color) = (.42,.12,1.2,1)
        [HDR] _Coeur("Couleur des points chauds", Color) = (.9,.7,1.6,1)
        _Rayon("Rayon", Float) = .7
        _Charge("Charge", Range(0,1)) = 0
        _Arrivee("Dissipation a l'arrivee", Range(0,1)) = 0
        _Veille("Presence au repos", Range(0,1)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One One
            ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Couleur, _Coeur; float _Rayon; half _Charge, _Arrivee, _Veille;
            CBUFFER_END
            struct Entree { float4 pos : POSITION; float2 uv : TEXCOORD0; float2 sorte : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; nointerpolation half sorte : TEXCOORD1; half force : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };

            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                float t = _Time.y, c = _Charge, a = _Arrivee; float3 p = e.pos.xyz; half sorte = e.sorte.x, force = 0; float g = e.sorte.y;
                float vie = max(c, a);
                if (sorte < .5)                       // sol
                { p.xz *= _Rayon * 1.12; force = saturate(.30 * _Veille + vie); }
                else if (sorte < 1.5)                 // colonne : elle s'eleve a la charge et s'evase a l'arrivee
                {
                    float h = lerp(.25, 2.5, smoothstep(0, 1, c)); h = lerp(h, 2.5, step(.001, a) * step(c, .001));
                    p.xz *= _Rayon * lerp(1, .86, p.y * c) * (1 + (1 - a) * step(.001, a) * .55); p.y *= h;
                    force = max(c * (.35 + .65 * c), a * a); if (vie < .002) p = 0;      // au repos : aucune surface a remplir
                }
                else if (sorte < 2.5)                 // anneaux : de plus en plus rapides
                {
                    float f = frac(g + t * .28 + c * c * 1.4); float bande = p.y;
                    p.xz *= _Rayon * lerp(1.02, .62, f) * (1 + (1 - a) * step(.001, a) * .8); p.y = f * 2.3 + bande * .055;
                    force = sin(f * 3.14159) * max(c * c, a * .8); if (vie < .02) p = 0;
                }
                else                                  // poussieres : toujours presentes, discretes
                {
                    float f = frac(g * 7.31 + t * lerp(.05, .09, frac(g * 13.7)) + c * c * 1.2), an = g * 50.27 + t * .35 + c * c * 5 + f * 2.2;
                    float r = _Rayon * lerp(.98, .30, f * c) * lerp(.72, 1, frac(g * 3.7)) * (1 + (1 - a) * step(.001, a) * .6);
                    float3 centre = float3(cos(an) * r, .05 + f * lerp(.95, 2.5, max(c, a)), sin(an) * r);
                    float taille = lerp(.008, .016, frac(g * 5.3)) * (1 + .7 * vie); force = sin(f * 3.14159) * saturate(.55 * _Veille + vie);
                    float3 vue = TransformWorldToView(TransformObjectToWorld(centre)); vue.xy += p.xy * taille;
                    s.pos = mul(UNITY_MATRIX_P, float4(vue, 1)); s.uv = e.uv; s.sorte = sorte; s.force = force; return s;
                }
                s.pos = TransformObjectToHClip(p); s.uv = e.uv; s.sorte = sorte; s.force = force; return s;
            }

            half4 Pixel(Sortie s) : SV_Target
            {
                float t = _Time.y; half v = 0, chaud = 0;
                if (s.sorte < .5)
                {
                    float r = length(s.uv), an = atan2(s.uv.x, s.uv.y) / 6.28318 + .5;
                    half bord = saturate(1 - abs(r - .89) * 26);
                    half fait = step(an, _Charge) * step(.001, _Charge);                            // arc de progression
                    half crans = step(.62, frac(an * 24 + t * .15)) * saturate(1 - abs(r - .78) * 30) * .5;
                    half onde = saturate(1 - abs(r - frac(t * .22)) * 9) * (1 - frac(t * .22)) * .28;
                    half halo = saturate(1 - r) * (_Charge * .55 + _Arrivee * .8);
                    v = (bord * (.45 + 1.5 * fait) + crans + onde + halo) * saturate((1 - r) * 14); chaud = bord * fait;
                }
                else if (s.sorte < 1.5)
                {
                    float h = s.uv.y, u = s.uv.x;                                                   // filaments en helice, deux sens
                    half f1 = pow(abs(sin((u * 5 + h * .9 - t * (.25 + _Charge * .5)) * 3.14159)), 22);
                    half f2 = pow(abs(sin((u * 3 - h * .6 + t * .18) * 3.14159)), 30);
                    half perle = pow(abs(sin((h * 3 - t * 1.6 + floor(u * 5 + h * .9 - t * (.25 + _Charge * .5)) * .37) * 3.14159)), 6);
                    half fondu = (1 - h) * (1 - h) * saturate(h * 30);
                    v = (f1 * (.45 + perle) + f2 * .35 + .10 * (1 - h)) * fondu * 1.25; chaud = f1 * perle * fondu;
                }
                else if (s.sorte < 2.5) { v = saturate(1 - abs(s.uv.y * 2 - 1)); chaud = v * .35; }
                else { half d = saturate(1 - length(s.uv)); v = d * d * 2; chaud = d * d * d; }
                return half4((_Couleur.rgb * v + _Coeur.rgb * chaud) * s.force, 1);
            }
            ENDHLSL
        }
    }
}
