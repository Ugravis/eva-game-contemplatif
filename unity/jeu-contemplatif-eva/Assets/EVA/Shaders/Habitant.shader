// Habitants « là sans être là » : leur image est vue comme dans une eau qui bouge. Nette au visage, brisee en lames vers le bas.
// Les lames sont decoupees par la couverture de l'anticrenelage : aucun melange, aucun tri. Donnees par sommet : voir Habitants.cs.
Shader "EVA/Habitant"
{
    Properties
    {
        [MainTexture] _BaseMap("Planche", 2D) = "white" {}
        [MainColor] _BaseColor("Couleur", Color) = (1,1,1,1)
        [Toggle(_EMISSION)] _Emet("Emission", Float) = 0
        [NoScaleOffset] _EmissionMap("Texture d'emission", 2D) = "white" {}
        [HDR] _EmissionColor("Couleur d'emission", Color) = (0,0,0,1)
        _Vif("Eclat des couleurs", Range(0,2)) = 1.06
        _Bris("Force du reflet brise", Range(0,1)) = 1
        _Vitesse("Vitesse de l'eau", Range(0,3)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest" }
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode"="UniversalForward" }
            Cull Off AlphaToMask On
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma shader_feature_local_fragment _EMISSION
            #pragma multi_compile_fragment _ SHADOWS_SHADOWMASK
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            TEXTURE2D(_EmissionMap); SAMPLER(sampler_EmissionMap);
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST; half4 _BaseColor; half4 _EmissionColor; half _Emet, _Vif, _Bris, _Vitesse;
            CBUFFER_END
            #include "Capsule.hlsl"

            struct Entree
            {
                float4 pos : POSITION; float3 normale : NORMAL; half4 couleur : COLOR;
                float2 uv : TEXCOORD0;          // place dans la case, de 0 a 1
                float4 cadre : TEXCOORD1;       // case dans la planche : coin, puis largeur (negative en miroir) et hauteur
                float4 corps : TEXCOORD2;       // sommet du crane et taille d'une lame, en part de la case ; graine ; largeur de la case en metres
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Sortie
            {
                float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float4 cadre : TEXCOORD1; float4 corps : TEXCOORD2;
                half4 lumiere : TEXCOORD3;      // lumiere recue, puis presence
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Sortie Sommet(Entree e)
            {
                Sortie s = (Sortie)0; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                float3 monde = TransformObjectToWorld(e.pos.xyz); s.pos = TransformWorldToHClip(monde); s.uv = e.uv; s.cadre = e.cadre; s.corps = e.corps;
                half3 n = half3(0, 1, 0); half ombre = 1;
                #if SHADOWS_SHADOWMASK
                ombre = saturate(1.0h + dot(unity_ProbesOcclusion - 1.0h, half4(_MainLightOcclusionProbes)));
                #endif
                half3 l = max(0, SampleSH(n)) + _MainLightColor.rgb * (saturate(dot(n, (half3)_MainLightPosition.xyz)) * ombre);
                s.lumiere = half4(l * (1 - _CapsuleReglage.x) + LueurRouge(monde, n) + LumiereLampe(monde, n), e.couleur.a); return s;
            }

            half4 Pixel(Sortie s) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(s);
                half presence = s.lumiere.a;
                // 0 au visage, 1 aux pieds. Quand le joueur approche trop, tout se brise, visage compris.
                half f = saturate((1 - s.uv.y / s.corps.x - 0.22) / 0.78) * _Bris; f = saturate(f + (1 - presence) * 1.1h);
                float ph = s.uv.y / s.corps.y, rang = floor(ph); half u = (half)(ph - rang), w = (half)fwidth(ph);
                float alea = frac(sin((rang + s.corps.z * 17.0) * 12.9898) * 4375.85), t = _Time.y * _Vitesse;
                float derive = (sin(rang * 0.83 + t * 1.7 + s.corps.z) * 0.016 + sin(t * (0.6 + alea * 0.7) + alea * 40.0) * 0.030) * pow(f, 1.4) / s.corps.w;
                float2 place = float2(s.uv.x + derive, s.uv.y), planche = s.cadre.xy + place * s.cadre.zw, fixe = s.cadre.xy + s.uv * s.cadre.zw;
                // Les decalages d'une lame a l'autre ne doivent pas tromper le choix de la finesse : derivees de l'image fixe.
                float2 dx = ddx(fixe), dy = ddy(fixe); half4 tex = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, planche, dx, dy);
                half dedans = step(0, place.x) * step(place.x, 1);
                half demi = 0.62h - 0.44h * f - 0.55h * (1 - presence);
                half lame = saturate((demi - abs(u - 0.5h)) / max(w, 1e-3h) + 0.5h);
                half a = smoothstep(0.30h, 0.70h, tex.a) * lame * dedans * (1 - 0.28h * smoothstep(0.40h, 0.85h, f)); clip(a - 0.10h);

                half3 base = tex.rgb * _BaseColor.rgb; half gris = dot(base, half3(0.3333h, 0.3333h, 0.3333h)); base = max(0, gris + (base - gris) * _Vif);
                // Une arete claire sur chaque lame, comme le ciel accroche par une ride.
                half arete = saturate(1 - abs(u - 0.70h) * 7) * f; base = base * (1 + 0.20h * f) + half3(0.13h, 0.10h, 0.17h) * arete;
                half3 c = base * s.lumiere.rgb;
                #if _EMISSION
                c += SAMPLE_TEXTURE2D_GRAD(_EmissionMap, sampler_EmissionMap, planche, dx, dy).rgb * _EmissionColor.rgb;
                #endif
                return half4(c * (1 + _CapsuleReglage.y), a);
            }
            ENDHLSL
        }
    }
}
