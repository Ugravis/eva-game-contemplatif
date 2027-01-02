using UnityEditor;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>Reglages d'import des dossiers EVA, pour un casque autonome.</summary>
    class ReglagesImport : AssetPostprocessor
    {
        void OnPreprocessModel()
        {
            var m = (ModelImporter)assetImporter;
            if (assetPath.StartsWith("Assets/EVA/Mains/"))
            {
                // Mains articulees du paquet Unity XR Hands, allegees par les niveaux de detail du maillage.
                m.importAnimation = m.importCameras = m.importLights = m.importBlendShapes = false;
                m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.NoAvatar; m.materialImportMode = ModelImporterMaterialImportMode.None;
                m.generateMeshLods = true; m.isReadable = false;
                return;
            }
            if (!assetPath.StartsWith("Assets/EVA/Modeles/")) return;
            m.importAnimation = m.importCameras = m.importLights = m.importBlendShapes = m.importVisibility = false;
            m.animationType = ModelImporterAnimationType.None;
            m.isReadable = false;
            m.importNormals = ModelImporterNormals.Import;
            m.importTangents = ModelImporterTangents.CalculateMikk;
            m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            m.materialLocation = ModelImporterMaterialLocation.InPrefab;
            m.generateSecondaryUV = true;
            m.secondaryUVMarginMethod = ModelImporterSecondaryUVMarginMethod.Manual;
            m.secondaryUVPackMargin = 4;
            m.secondaryUVHardAngle = 60;
        }

        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/EVA/Sons/")) return;
            var s = (AudioImporter)assetImporter; string nom = System.IO.Path.GetFileName(assetPath);
            bool longue = nom.StartsWith("Musique_") || nom.StartsWith("Ambiance_");      // lues en flux ; le reste est en memoire
            s.forceToMono = !longue; s.loadInBackground = longue;
            var r = s.defaultSampleSettings;
            r.loadType = longue ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad;
            r.compressionFormat = longue ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; r.quality = .6f; r.preloadAudioData = !longue;
            s.defaultSampleSettings = r;
        }

        void OnPreprocessTexture()
        {
            bool ciel = assetPath.StartsWith("Assets/EVA/Ciels/");
            if (!ciel && !assetPath.StartsWith("Assets/EVA/Textures/")) return;
            var t = (TextureImporter)assetImporter;
            bool normale = assetPath.EndsWith("_N.png");
            t.textureType = normale ? TextureImporterType.NormalMap : TextureImporterType.Default;
            t.mipmapEnabled = !ciel;        // sans quoi une couture apparait a l'arriere du ciel
            t.wrapModeU = TextureWrapMode.Repeat;
            t.wrapModeV = ciel ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
            t.anisoLevel = ciel ? 1 : 4;
            bool personnes = false; foreach (var n in new[] { "Commun_Marche_", "Commun_Gestes", "S3_Figes", "S4_Cortege", "S4_Recueil", "S5_Salut" }) personnes |= assetPath.Contains(n);      // vues de pres : pleine definition
            t.maxTextureSize = ciel || personnes ? 4096 : 2048;
            if (personnes) { t.alphaIsTransparency = true; t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = .5f; }
            bool dessin = assetPath.Contains("/Interface_") || assetPath.Contains("/Portrait_") || assetPath.Contains("S1_Sortie");      // lus de pres : bords nets, pas de repetition
            if (dessin) { t.alphaIsTransparency = true; t.wrapModeU = t.wrapModeV = TextureWrapMode.Clamp; }
            var a = t.GetPlatformTextureSettings("Android");
            a.overridden = true;
            a.maxTextureSize = t.maxTextureSize;
            a.format = dessin ? TextureImporterFormat.ASTC_4x4 : normale || ciel ? TextureImporterFormat.ASTC_5x5 : TextureImporterFormat.ASTC_6x6;
            t.SetPlatformTextureSettings(a);
        }
    }
}
