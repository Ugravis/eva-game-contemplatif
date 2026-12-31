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
            t.maxTextureSize = ciel ? 4096 : 2048;
            if ((assetPath.Contains("Commun_Marche_") || assetPath.Contains("Commun_Gestes"))) { t.alphaIsTransparency = true; t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = .5f; }
            var a = t.GetPlatformTextureSettings("Android");
            a.overridden = true;
            a.maxTextureSize = t.maxTextureSize;
            a.format = normale || ciel ? TextureImporterFormat.ASTC_5x5 : TextureImporterFormat.ASTC_6x6;
            t.SetPlatformTextureSettings(a);
        }
    }
}
