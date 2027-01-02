// Eclairage de la capsule, donne par Introduction.cs. Tout a 0 : aucun effet, les autres scenes ne changent pas.
#ifndef EVA_CAPSULE
#define EVA_CAPSULE
float4 _CapsuleRouge;       // place de la lueur rouge dans le monde, puis sa force
half4 _CapsuleReglage;      // x : part de lumiere retiree ; y : eblouissement a l'ouverture de la porte

// Calculee par sommet : une lumiere de plus, sans le prix d'une lumiere temps reel.
half3 LueurRouge(float3 monde, half3 n)
{
    float3 v = _CapsuleRouge.xyz - monde; float d2 = dot(v, v);
    return half3(1.0h, 0.075h, 0.035h) * (half)(_CapsuleRouge.w / (1 + 1.6 * d2)) * saturate(dot(n, (half3)(v * rsqrt(max(d2, 1e-3)))) * 0.7h + 0.3h);
}

// Lampe tenue en main (Lampe.cs) : la torche de la capsule, ou la pierre solaire du temple. Une seule a la fois ; force 0, aucun cout.
float4 _LampePos;           // place, puis force
float4 _LampeDir;           // sens, puis cosinus du bord du cone ; -2 : tout autour
half4 _LampeCouleur;        // couleur, puis attenuation
half3 LumiereLampe(float3 monde, half3 n)
{
    if (_LampePos.w <= 0) return 0;
    float3 v = _LampePos.xyz - monde; float d2 = dot(v, v); half3 l = (half3)(v * rsqrt(max(d2, 1e-4)));
    half cone = _LampeDir.w < -1 ? 1.0h : smoothstep((half)_LampeDir.w, (half)_LampeDir.w + 0.10h, dot(-l, (half3)_LampeDir.xyz));
    return _LampeCouleur.rgb * ((half)(_LampePos.w / (1 + _LampeCouleur.w * d2)) * cone * saturate(dot(n, l)));
}
#endif
