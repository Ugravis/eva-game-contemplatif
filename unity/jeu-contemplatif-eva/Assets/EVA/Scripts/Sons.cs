using System;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Eva
{
    /// <summary>
    /// Tout le son du jeu, conserve d'une scene a l'autre : musique et ambiance en fondu d'un lieu a l'autre, sources
    /// posees dans l'espace, sons des interactions. 16 sources au plus, et la musique baisse pendant une replique.
    /// </summary>
    public class Sons : MonoBehaviour
    {
        public static Sons Instance { get; private set; }

        [Range(0, 1)] public float volumeMusique = .55f, volumeAmbiance = .8f, volumeSources = .8f, volumeInteractions = .9f, volumeTextes = .5f;
        [Range(0, 1), Tooltip("Part de musique gardee pendant une replique.")] public float musiqueSousReplique = .4f;
        public AudioReverbZone salle;

        const int NbPoints = 9;      // avec 2 musiques, 2 fonds, 2 sons sans place et 1 ecriture : 16
        // Priorite d'Unity : 0 est la plus haute.
        const int PTexte = 0, PInteraction = 40, PMusique = 90, PAmbiance = 160;

        /// <summary>Deux sources qui se relaient pour un fondu.</summary>
        class Piste
        {
            public AudioSource a, b; public float volA, but, duree = 4f, volB, partB;
            public void Passer(AudioClip c, float v, float d)
            {
                but = v; duree = Mathf.Max(.02f, d);
                if (a.clip == c && (a.isPlaying || !c)) return;
                // Piste deja muette : ce qui s'eteint encore de l'autre cote garde son fondu, au lieu d'etre coupe net.
                if (a.clip) { (a, b) = (b, a); volB = volA; partB = Mathf.Max(volB, .01f); } volA = 0f;
                a.Stop(); a.clip = c; if (c) a.Play();
            }
            public void Avancer(float k)
            {
                volA = Mathf.MoveTowards(volA, a.clip ? but : 0f, Time.unscaledDeltaTime / duree * Mathf.Max(but, .3f));
                volB = Mathf.MoveTowards(volB, 0f, Time.unscaledDeltaTime / duree * partB);
                a.volume = volA * k; b.volume = volB * k; if (volB <= 0f && b.isPlaying) { b.Stop(); b.clip = null; }
            }
        }

        class Point { public AudioSource s; public Ambiance.Source source; public float volume, prochain; public int priorite; }

        Piste musique, fond; AudioSource texteA, texteB, ecriture;
        Point[] libres; float[] reglage = new float[0], butReglage = new float[0], prochain = new float[0]; Point[] boucles = new Point[0];
        Ambiance.Lieu lieu; float baisse = 1f, dureeSources;
        public string LieuActif => lieu != null ? lieu.nom : "";
        /// <summary>Nombre de sources en train de jouer, pour les controles.</summary>
        public int Actives { get { int n = 0; foreach (var s in GetComponentsInChildren<AudioSource>()) if (s.isPlaying) n++; return n; } }
        public bool MusiqueJoue => musique.a.isPlaying && musique.but > 0f;
        public float NiveauMusique => musique.a.volume;

        void Awake()
        {
            if (Instance) return;      // joueur en double, detruit par Joueur
            Instance = this;
            musique = new Piste { a = Creer("Musique A", PMusique), b = Creer("Musique B", PMusique) };
            fond = new Piste { a = Creer("Fond A", PAmbiance), b = Creer("Fond B", PAmbiance) };
            foreach (var s in new[] { musique.a, musique.b, fond.a, fond.b }) s.loop = true;
            texteA = Creer("Textes A", PTexte); texteB = Creer("Textes B", PTexte); ecriture = Creer("Ecriture", PTexte);
            libres = new Point[NbPoints];
            for (int i = 0; i < NbPoints; i++)
            {
                var s = Creer("Point " + (i + 1), PAmbiance); s.spatialBlend = 1f; s.rolloffMode = AudioRolloffMode.Linear; s.dopplerLevel = 0f; s.reverbZoneMix = 1f; libres[i] = new Point { s = s };
            }
            SceneManager.sceneUnloaded += Quittee;
        }

        void OnDestroy() { if (Instance != this) return; Instance = null; SceneManager.sceneUnloaded -= Quittee; }

        AudioSource Creer(string nom, int priorite)
        {
            var g = new GameObject(nom); g.transform.SetParent(transform, false); var s = g.AddComponent<AudioSource>(); s.playOnAwake = false; s.priority = priorite; s.spatialBlend = 0f; s.reverbZoneMix = 0f; return s;
        }

        void Quittee(Scene s) { if (lieu != null) Aller(null, 2f); }

        // ---------------------------------------------------------------- Lieux

        /// <summary>Change de lieu. duree : fondu en secondes, 0 pour une coupure voulue.</summary>
        public void Aller(Ambiance.Lieu l, float duree = 4f)
        {
            if (l == lieu) return;
            for (int i = 0; i < boucles.Length; i++) if (boucles[i] != null) boucles[i].source = null;      // s'eteignent en fondu
            lieu = l; dureeSources = Mathf.Max(.05f, Mathf.Min(duree, 2f));
            int n = l != null ? l.sources.Length : 0;
            reglage = new float[n]; butReglage = new float[n]; prochain = new float[n]; boucles = new Point[n];
            for (int i = 0; i < n; i++) { reglage[i] = butReglage[i] = 1f; prochain[i] = Time.time + UnityEngine.Random.Range(.5f, 1f) * Mathf.Max(1f, l.sources[i].attente.x); }
            fond.Passer(l?.fond, l != null ? l.volumeFond : 0f, duree);
            if (l == null || l.musiqueDesLArrivee || !l.musique) musique.Passer(l?.musique, l != null ? l.volumeMusique : 0f, duree); else musique.Passer(null, 0f, duree);
            salle.reverbPreset = l != null ? l.salle : AudioReverbPreset.Off;
        }

        /// <summary>Lance la musique du lieu, quand elle attend un evenement.</summary>
        public void LancerMusique(float duree = 3f) { if (lieu != null) musique.Passer(lieu.musique, lieu.volumeMusique, duree); }

        /// <summary>Morceau joue une fois a la place de la musique du lieu, qui prend la suite avec LancerMusique.</summary>
        public void JouerMorceau(AudioClip c, float volume, float duree = .05f) => musique.Passer(c, volume, duree);

        /// <summary>Change le volume d'une source du lieu, par son nom : 0 muette, 1 normale.</summary>
        public void Regler(string nom, float facteur) { if (lieu != null) for (int i = 0; i < reglage.Length; i++) if (lieu.sources[i].nom == nom) butReglage[i] = facteur; }

        // ---------------------------------------------------------------- Sons courts

        /// <summary>Son d'une interaction, a sa place dans l'espace.</summary>
        public AudioSource Jouer(AudioClip c, Vector3 pos, float volume = 1f, float portee = 12f) => Lancer(c, pos, volume * volumeInteractions, portee, PInteraction)?.s;

        /// <summary>Lettre qui s'ecrit. Elle a sa propre source : plusieurs par seconde, elles coupaient les sons longs (motif, acouphene).</summary>
        public void Ecrire(AudioClip c, float volume, float hauteur) { if (!c) return; ecriture.pitch = hauteur; ecriture.volume = volume * volumeTextes; ecriture.clip = c; ecriture.Play(); }

        /// <summary>Son sans place dans l'espace : panneau, motif, coups.</summary>
        public void JouerTexte(AudioClip c, float volume, float hauteur = 1f)
        {
            if (!c) return; (texteA, texteB) = (texteB, texteA); texteA.pitch = hauteur; texteA.volume = volume * volumeTextes; texteA.clip = c; texteA.Play();
        }

        Point Lancer(AudioClip c, Vector3 pos, float v, float portee, int priorite)
        {
            if (!c) return null;
            Point p = null;
            foreach (var x in libres) if (!x.s.isPlaying) { p = x; break; }
            if (p == null)      // plus de place : une source moins importante la cede
            {
                foreach (var x in libres) if (x.priorite > priorite && (p == null || x.priorite > p.priorite || (x.priorite == p.priorite && x.s.volume < p.s.volume))) p = x;
                if (p == null) return null;
                for (int i = 0; i < boucles.Length; i++) if (boucles[i] == p) boucles[i] = null;
                p.s.Stop();
            }
            p.source = null; p.volume = v; p.priorite = priorite;
            var s = p.s; s.transform.position = pos; s.clip = c; s.loop = false; s.pitch = 1f; s.volume = v; s.minDistance = .4f; s.maxDistance = portee; s.priority = priorite; s.Play(); return p;
        }

        void Update()
        {
            if (Instance != this) return;
            bool parle = Textes.Instance && Textes.Instance.Parle;
            baisse = Mathf.MoveTowards(baisse, parle ? 0f : 1f, Time.unscaledDeltaTime / .6f);
            musique.Avancer(volumeMusique * Mathf.Lerp(musiqueSousReplique, 1f, baisse)); fond.Avancer(volumeAmbiance * Mathf.Lerp(.75f, 1f, baisse));
            Sources();
            if (Joueur.Instance) salle.transform.position = Joueur.Instance.tete.position;
        }

        void Sources()
        {
            for (int i = 0; i < boucles.Length; i++)
            {
                var x = lieu.sources[i]; reglage[i] = Mathf.MoveTowards(reglage[i], butReglage[i], Time.deltaTime / 1.2f);
                if (!x.place || x.sons.Length == 0) continue;
                if (x.boucle)
                {
                    if (boucles[i] == null)
                    {
                        boucles[i] = Lancer(x.sons[0], x.place.position, 0f, x.portee, PAmbiance); if (boucles[i] == null) continue;
                        boucles[i].source = x; boucles[i].s.loop = true; boucles[i].s.time = UnityEngine.Random.value * x.sons[0].length * .9f;
                    }
                    boucles[i].volume = x.volume * volumeSources * reglage[i];
                }
                else if (Time.time > prochain[i])
                {
                    prochain[i] = Time.time + UnityEngine.Random.Range(x.attente.x, x.attente.y);
                    var p = Lancer(x.sons[UnityEngine.Random.Range(0, x.sons.Length)], x.place.position + UnityEngine.Random.insideUnitSphere * x.dispersion, x.volume * volumeSources * reglage[i] * UnityEngine.Random.Range(.7f, 1f), x.portee, PAmbiance);
                    if (p != null) p.s.pitch = UnityEngine.Random.Range(.94f, 1.06f);
                }
            }
            foreach (var p in libres)
            {
                if (!p.s.loop || !p.s.isPlaying) continue;
                p.s.volume = Mathf.MoveTowards(p.s.volume, p.source != null ? p.volume : 0f, Time.deltaTime / Mathf.Max(.05f, dureeSources));
                if (p.source != null) p.s.transform.position = p.source.place ? p.source.place.position : p.s.transform.position;
                else if (p.s.volume <= 0f) { p.s.Stop(); p.s.loop = false; }
            }
        }
    }
}
