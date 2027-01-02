// Shader unique du decor : texture x couleur de sommet, lumieres precalculees et soleil masque.
// Un seul passage par objet, une seule lumiere temps reel, pas d'ombre temps reel.
Shader "EVA/Decor"
{
    Properties
    {
        [MainTexture] _BaseMap("Texture", 2D) = "white" {}
        [MainColor] _BaseColor("Couleur", Color) = (1,1,1,1)
        [ToggleUI] _Teinte("Multiplier par la couleur de sommet", Float) = 1
        [Toggle(_NORMALMAP)] _Relief("Relief", Float) = 0
        [NoScaleOffset] _BumpMap("Normale", 2D) = "bump" {}
        _BumpScale("Force du relief", Range(0,2)) = 1
        [Toggle(_REFLETS)] _Reflets("Reflets", Float) = 0
        _Rugosite("Rugosite", Range(0,1)) = 0.9
        _Metal("Metal", Range(0,1)) = 0
        [Toggle(_EMISSION)] _Emet("Emission", Float) = 0
        [NoScaleOffset] _EmissionMap("Texture d'emission", 2D) = "white" {}
        [HDR] _EmissionColor("Couleur d'emission", Color) = (0,0,0,1)
        [ToggleUI] _TeinteEmission("Emission par la couleur de sommet", Float) = 0
        [Toggle(_ALPHATEST_ON)] _Decoupe("Decoupe", Float) = 0
        _Cutoff("Seuil de decoupe", Range(0,1)) = 0.5
        [ToggleUI] _Fondu("Effacement par l'opacite de sommet", Float) = 0
        _Defilement("Defilement UV par seconde", Vector) = (0,0,0,0)
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Faces cachees", Float) = 2
        _Pochoir("Marque laissee dans l'image (1 : livre tenu, l'interface s'efface devant lui)", Float) = 0
        [HideInInspector] _NormaleFixe("Normale imposee, dans le monde (w : 1 pour l'imposer)", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Cull [_Cull]

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
        TEXTURE2D(_EmissionMap); SAMPLER(sampler_EmissionMap);
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST; half4 _BaseColor; half4 _EmissionColor; float4 _Defilement;
            half _Teinte, _TeinteEmission, _BumpScale, _Rugosite, _Metal, _Cutoff;
            half _Relief, _Reflets, _Emet, _Decoupe, _Cull, _Fondu, _Pochoir; float4 _NormaleFixe;
        CBUFFER_END
        // Les couleurs de sommet arrivent de Blender en sRGB.
        half3 CouleurSommet(half3 c) { return c * (c * (c * 0.305306011h + 0.682171111h) + 0.012522878h); }
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode"="UniversalForward" }
            Stencil { Ref [_Pochoir] Comp Always Pass Replace }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma shader_feature_local _NORMALMAP
            #pragma shader_feature_local_fragment _REFLETS
            #pragma shader_feature_local_fragment _EMISSION
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile_fragment _ SHADOWS_SHADOWMASK
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Capsule.hlsl"

            struct Entree
            {
                float4 pos : POSITION; float3 normale : NORMAL; float4 tangente : TANGENT;
                half4 couleur : COLOR; float2 uv : TEXCOORD0; float2 uvLumiere : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Sortie
            {
                float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 couleur : COLOR; half3 rouge : TEXCOORD5;
                float3 monde : TEXCOORD1; half3 normale : TEXCOORD2;
                #if _NORMALMAP
                half4 tangente : TEXCOORD3;
                #endif
                #if LIGHTMAP_ON
                float2 uvLumiere : TEXCOORD4;
                #else
                half3 ambiance : TEXCOORD4;
                #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Sortie Sommet(Entree e)
            {
                Sortie s = (Sortie)0;
                UNITY_SETUP_INSTANCE_ID(e); UNITY_TRANSFER_INSTANCE_ID(e, s); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                s.monde = TransformObjectToWorld(e.pos.xyz);
                s.pos = TransformWorldToHClip(s.monde);
                s.normale = TransformObjectToWorldNormal(e.normale); s.rouge = LueurRouge(s.monde, s.normale);
                #if _NORMALMAP
                s.tangente = half4(TransformObjectToWorldDir(e.tangente.xyz), e.tangente.w * GetOddNegativeScale());
                #endif
                s.uv = TRANSFORM_TEX(e.uv, _BaseMap) + frac(_Defilement.xy * _Time.y);
                s.couleur = half4(CouleurSommet(e.couleur.rgb), e.couleur.a);
                #if LIGHTMAP_ON
                s.uvLumiere = e.uvLumiere * unity_LightmapST.xy + unity_LightmapST.zw;
                #else
                s.ambiance = max(0, SampleSH(lerp(s.normale, (half3)_NormaleFixe.xyz, (half)_NormaleFixe.w)));
                #endif
                return s;
            }

            half4 Pixel(Sortie s, FRONT_FACE_TYPE face : FRONT_FACE_SEMANTIC) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(s); UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(s);
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, s.uv);
                #if _ALPHATEST_ON
                // Effacement en trame : aucun melange, donc aucun tri et aucun cout de transparence.
                half trame = frac(52.9829189 * frac(dot(floor(s.pos.xy), float2(0.06711056, 0.00583715))));
                clip(min(tex.a - _Cutoff, lerp(1.0h, s.couleur.a * 1.02h - 0.01h - trame, _Fondu)));
                #endif
                half3 base = tex.rgb * _BaseColor.rgb * lerp(half3(1,1,1), s.couleur.rgb, _Teinte);

                half3 n = normalize(s.normale) * IS_FRONT_VFACE(face, 1, -1); n = lerp(n, (half3)_NormaleFixe.xyz, (half)_NormaleFixe.w);
                #if _NORMALMAP
                half3 nt = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, s.uv), _BumpScale);
                half3 b = cross(s.normale, s.tangente.xyz) * s.tangente.w;
                n = normalize(nt.x * s.tangente.xyz + nt.y * b + nt.z * n);
                #endif

                #if LIGHTMAP_ON
                half3 indirect = SAMPLE_GI(s.uvLumiere, half3(0,0,0), n);
                half4 masque = SAMPLE_SHADOWMASK(s.uvLumiere);
                #else
                half3 indirect = s.ambiance;
                half4 masque = unity_ProbesOcclusion;
                #endif
                half ombre = 1;
                #if SHADOWS_SHADOWMASK
                ombre = saturate(1.0h + dot(masque - 1.0h, half4(_MainLightOcclusionProbes)));
                #endif
                half3 l = _MainLightPosition.xyz;
                half ndl = saturate(dot(n, l)) * ombre;
                half3 diffus = base * (1 - _Metal);
                half3 c = diffus * ((indirect + _MainLightColor.rgb * ndl) * (1 - _CapsuleReglage.x) + s.rouge + LumiereLampe(s.monde, n));

                #if _REFLETS
                half3 v = GetWorldSpaceNormalizeViewDir(s.monde);
                half3 f0 = lerp(half3(0.04,0.04,0.04), base, _Metal);
                half fresnel = pow(1 - saturate(dot(n, v)), 5);
                half3 spec = f0 + max(0, (1 - _Rugosite) - f0) * fresnel;
                c += GlossyEnvironmentReflection(reflect(-v, n), _Rugosite, 1.0h) * spec * (1 - _CapsuleReglage.x);
                half3 h = SafeNormalize(l + v);
                half ndh = saturate(dot(n, h)); half r2 = max(_Rugosite * _Rugosite, 0.02h); r2 *= r2;
                half d = ndh * ndh * (r2 - 1) + 1.0001h;
                c += _MainLightColor.rgb * ndl * f0 * min(r2 / (4 * d * d * max(0.1h, saturate(dot(l, h))) * (_Rugosite * 2 + 0.5h)), 8.0h);
                #endif
                #if _EMISSION
                c += SAMPLE_TEXTURE2D(_EmissionMap, sampler_EmissionMap, s.uv).rgb * _EmissionColor.rgb * lerp(half3(1,1,1), s.couleur.rgb, _TeinteEmission);
                #endif
                return half4(c * (1 + _CapsuleReglage.y), 1);
            }
            ENDHLSL
        }

        // Inutilisee tant que les ombres temps reel sont coupees.
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On ColorMask 0
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma multi_compile_instancing
            struct Entree { float4 pos : POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Sortie { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Sortie Sommet(Entree e)
            {
                Sortie s; UNITY_SETUP_INSTANCE_ID(e); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(s);
                s.pos = TransformObjectToHClip(e.pos.xyz); s.uv = TRANSFORM_TEX(e.uv, _BaseMap); return s;
            }
            half4 Pixel(Sortie s) : SV_Target
            {
                #if _ALPHATEST_ON
                clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, s.uv).a - _Cutoff);
                #endif
                return 0;
            }
            ENDHLSL
        }

        // Lu par le precalcul des lumieres : couleur et emission reelles du decor.
        Pass
        {
            Name "Meta"
            Tags { "LightMode"="Meta" }
            Cull Off
            HLSLPROGRAM
            #pragma vertex Sommet
            #pragma fragment Pixel
            #pragma shader_feature_local_fragment _EMISSION
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/MetaInput.hlsl"
            struct Entree { float4 pos : POSITION; half4 couleur : COLOR; float2 uv0 : TEXCOORD0; float2 uv1 : TEXCOORD1; float2 uv2 : TEXCOORD2; };
            struct Sortie { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 couleur : COLOR; };
            Sortie Sommet(Entree e)
            {
                Sortie s; s.pos = UnityMetaVertexPosition(e.pos.xyz, e.uv1, e.uv2);
                s.uv = TRANSFORM_TEX(e.uv0, _BaseMap); s.couleur = CouleurSommet(e.couleur.rgb); return s;
            }
            half4 Pixel(Sortie s) : SV_Target
            {
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, s.uv);
                #if _ALPHATEST_ON
                clip(tex.a - _Cutoff);
                #endif
                MetaInput m = (MetaInput)0;
                m.Albedo = tex.rgb * _BaseColor.rgb * lerp(half3(1,1,1), s.couleur, _Teinte);
                #if _EMISSION
                m.Emission = SAMPLE_TEXTURE2D(_EmissionMap, sampler_EmissionMap, s.uv).rgb * _EmissionColor.rgb * lerp(half3(1,1,1), s.couleur, _TeinteEmission);
                #endif
                return UnityMetaFragment(m);
            }
            ENDHLSL
        }
    }
}
