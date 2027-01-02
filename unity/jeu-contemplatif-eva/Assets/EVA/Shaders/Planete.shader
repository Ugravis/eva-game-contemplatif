// Scene 3 : la planete qui se brise. Tout bouge ici, tres lentement et sans fin : les plaques s'ecartent, le coeur coule, les eclats s'en vont.
// Donnees du maillage (ConstruirePlanete.cs) : uv0 = image (xy), bord ou hauteur (z), genre (w : 0 croute, 1 tranche, 2 eclat, 3 coeur) ; uv1 = pivot, hasard ; uv2 = chemin, rotation.
Shader "EVA/Planete"
{
    Properties
    {
        _Peau("Peau, vue de face", 2D) = "gray" {}
        _Impact("Point d'impact, sur la boule de rayon 1", Vector) = (.06,-.16,-.98,0)
        _Jour("Direction du soleil, repere de la planete", Vector) = (-.62,.30,-.72,0)
        _Duree("Secondes pour que les plaques parcourent les deux tiers du chemin restant", Float) = 420
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull Back ZWrite On
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Peau); SAMPLER(sampler_Peau);
            CBUFFER_START(UnityPerMaterial)
                float4 _Peau_ST, _Impact, _Jour; float _Duree;
            CBUFFER_END
            float4 _PlaneteInstant;      // RecitLune, dernier instant revecu : x plaques refermees, y fissures violettes, z peau intacte, w onde de choc ; zero ailleurs. x negatif : plus brisee qu'a l'arrivee
            struct Entree { float4 pos : POSITION; float3 n : NORMAL; float4 a : TEXCOORD0; float4 b : TEXCOORD1; float4 c : TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float4 a : TEXCOORD0; float3 p : TEXCOORD1; half4 l : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };      // l : jour, bord de la boule, onde, distance a l'impact
            float3 Tourner(float3 v, float3 axe, float w) { float s, c; sincos(w, s, c); return v * c + cross(axe, v) * s + axe * dot(axe, v) * (1 - c); }
            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                float t = _Time.y; float3 p = e.pos.xyz, n = e.n; float d = distance(e.b.xyz, _Impact.xyz);
                float3 axe = normalize(cross(e.b.xyz + float3(.01, .02, 0), e.c.xyz + float3(.02, 0, .01)) + 1e-4);
                float ferme = 1 - _PlaneteInstant.x;
                if (e.a.w < 1.5)
                {
                    float loin = 1 - .55 * exp(-t / _Duree); loin *= ferme;                                   // deja brisee a l'arrivee, et jamais immobile
                    float souffle = sin(t * .21 - d * 3.2 + e.b.w * .25) * exp(-d * .9) * ferme;          // le coeur pousse, la croute se souleve
                    // Va-et-vient : chaque morceau a son rythme, de 13 a 22 s. On le voit en s'arretant pour regarder ; l'etat de la planete, lui, ne change pas.
                    float h = frac(e.b.w * 3.7), va = sin(t * lerp(.28, .48, h) + e.b.w * 2.3) * saturate(ferme), vient = sin(t * lerp(.22, .36, 1 - h) + e.b.w * 4.1) * saturate(ferme);
                    p = e.b.xyz + Tourner(p - e.b.xyz, axe, e.c.w * (loin + .05 * souffle + .15 * vient)) + e.c.xyz * (loin + .12 * va) + normalize(e.b.xyz) * (.014 * souffle + .015 * va + .05 * _PlaneteInstant.w * sin(d * 7 - t * 3));
                }
                else if (e.a.w < 2.5)
                {
                    float f = frac(t / (190 + 130 * frac(e.b.w * 7.3)) + e.b.w); axe = normalize(float3(sin(e.b.w * 40), cos(e.b.w * 23), .4));
                    p = e.b.xyz + Tourner(p - e.b.xyz, axe, e.c.w * f) * smoothstep(0, .08, f) * smoothstep(1, .72, f) * (1 - _PlaneteInstant.z) + e.c.xyz * f; n = Tourner(n, axe, e.c.w * f);
                }
                s.pos = TransformObjectToHClip(p); s.a = e.a; s.p = e.pos.xyz;
                float o = frac(t / 17) * 2.6 - .2, r = distance(normalize(e.pos.xyz), _Impact.xyz);
                s.l = half4(saturate(dot(n, normalize(_Jour.xyz))), pow(saturate(1 + n.z), 3), saturate(1 - abs(r - o) * 5) * exp(-o * 1.1), r); return s;
            }
            half4 Pixel(Sortie s) : SV_Target
            {
                half genre = s.a.w, sain = _PlaneteInstant.z, fend = _PlaneteInstant.y; half3 violet = half3(.30, .09, .80), blanc = half3(.92, .78, 1);
                if (genre > 2.5)
                {
                    float t = _Time.y * .045; float3 p = s.p * 5.2; p += .9 * sin(p.yzx * 1.3 + t * float3(1, -1.3, .8)); float a = sin(p.x + t) * sin(p.y - t * 1.2) + sin(p.z * 1.4 + p.x - t);
                    half v = pow(saturate(1 - abs(a) * .75), 3), pres = exp(-s.l.w * 1.9);
                    half3 feu = lerp(violet * (.55 + .5 * v), blanc, saturate(v * .55 * (.5 + pres) + pres * 1.1)) * (1 - .45 * s.l.y), sol = SAMPLE_TEXTURE2D(_Peau, sampler_Peau, normalize(s.p).xy * .5 + .5).rgb * (.045 + s.l.x);
                    return half4(lerp(feu, sol, sain * saturate(1 - fend * 2.5)), 1);
                }
                half3 c; half jour = .045 + s.l.x;
                if (genre > 1.5) c = half3(.20, .17, .25) * jour + violet * .10;
                else if (genre > .5) { half h = s.a.z; c = lerp(lerp(violet * 1.25, blanc, exp(-s.l.w * 3)), half3(.13, .09, .13) * (.35 + jour), smoothstep(0, .85, h)); }
                else
                {
                    half3 peau = SAMPLE_TEXTURE2D(_Peau, sampler_Peau, s.a.xy).rgb; half brule = exp(-s.l.w * s.l.w * 9) * (1 - sain);
                    c = lerp(peau, half3(.045, .03, .07), saturate(brule * 1.2)) * jour + half3(.10, .15, .42) * s.l.y * (.25 + jour);
                    half bord = s.a.z * s.a.z; bord *= bord; c += violet * (bord * bord * (.16 + 1.2 * brule) + .14 * brule + s.l.z * .22) * (1 - sain);
                    half front = saturate((fend * 2.6 - s.l.w) * 2);      // les fissures partent de l'impact et gagnent toute la boule
                    c += lerp(violet * 1.7, blanc, saturate(fend * 1.5 - s.l.w)) * (bord * bord + .22 * fend * bord) * front + violet * .5 * fend * fend * exp(-s.l.w * 2);
                }
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
}
