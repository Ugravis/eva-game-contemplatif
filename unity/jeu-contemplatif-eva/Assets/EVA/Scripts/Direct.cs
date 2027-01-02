using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Eva
{
    /// <summary>
    /// Envoie au PC ce que vit le joueur, pour le panneau « En direct » (dossier panel/). Une ligne de JSON par message, en TCP.
    /// Le casque cherche seul le PC : 127.0.0.1 d'abord (cable USB et « adb reverse »), puis un appel sur le reseau local, auquel le panneau repond.
    /// Tout le reseau est dans un fil a part : sans PC, sans Wi-Fi, ou si la liaison tombe, le jeu ne voit aucune difference.
    /// Rien de personnel n'est envoye : place dans la salle, gestes, lieux, repliques.
    /// </summary>
    public class Direct : MonoBehaviour
    {
        public const int Port = 47800; const string Question = "OUTREVOIX ?", Reponse = "OUTREVOIX !"; const int FileMax = 400; const float Pas = .1f;
        public static Direct Instance { get; private set; }
        /// <summary>Vrai tant que le panneau recoit.</summary>
        public static bool Relie => Instance && Instance.relie;

        readonly ConcurrentQueue<string> file = new ConcurrentQueue<string>(); Thread fil; volatile bool fini, relie, nouveau; readonly StringBuilder s = new StringBuilder(1024);
        string scene = "", page = "", etape = "", replique = "", voyage = ""; int zone = -1, images; float prochain, mesure, ips, debut; bool pret; Vector3 tete;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Creer() { if (Instance) return; var g = new GameObject("Direct"); DontDestroyOnLoad(g); Instance = g.AddComponent<Direct>(); }

        void OnEnable() { Interactif.Servi += Servi; Interactif.Pose += Lache; fil = new Thread(Reseau) { IsBackground = true, Name = "Direct" }; fil.Start(); }
        void OnDisable() { Interactif.Servi -= Servi; Interactif.Pose -= Lache; fini = true; if (Instance == this) Instance = null; }

        // ---------------------------------------------------------------- Ecriture, sans bibliotheque

        Direct Debut(string genre) { s.Clear(); s.Append("{\"t\":\"").Append(genre).Append("\",\"h\":").Append(Nombre(Time.realtimeSinceStartup - debut)); return this; }
        static string Nombre(float v) => float.IsNaN(v) || float.IsInfinity(v) ? "0" : v.ToString("0.###", CultureInfo.InvariantCulture);
        Direct N(string nom, float v) { s.Append(",\"").Append(nom).Append("\":").Append(Nombre(v)); return this; }
        Direct B(string nom, bool v) { s.Append(",\"").Append(nom).Append("\":").Append(v ? "true" : "false"); return this; }
        Direct T(string nom, string v) { s.Append(",\"").Append(nom).Append("\":"); Texte(v); return this; }
        Direct P(string nom, Vector3 v) { s.Append(",\"").Append(nom).Append("\":[").Append(Nombre(v.x)).Append(',').Append(Nombre(v.y)).Append(',').Append(Nombre(v.z)).Append(']'); return this; }
        void Texte(string v)
        {
            s.Append('"'); foreach (char c in v ?? "") { if (c == '"' || c == '\\') s.Append('\\').Append(c); else if (c == '\n') s.Append("\\n"); else if (c < ' ') s.Append(' '); else s.Append(c); } s.Append('"');
        }
        void Envoyer() { if (!relie) return; while (file.Count > FileMax) file.TryDequeue(out _); file.Enqueue(s.Append('}').ToString()); }

        // ---------------------------------------------------------------- Ce qui se passe

        void Servi(Interactif i)
        {
            if (!relie || !pret || i.geste == Geste.Monter && i.replique == "") return; var j = Joueur.Instance;
            Debut("geste").T("nom", i.name).T("action", i.action).T("geste", i.geste.ToString()).T("rep", i.replique).P("p", j.Origine.InverseTransformPoint(i.Centre)); Envoyer();
        }
        void Lache(Interactif i) { if (!relie || !pret) return; Debut("lache").T("nom", i.name); Envoyer(); }

        void Update()
        {
            images++; mesure += Time.unscaledDeltaTime; if (mesure >= 1f) { ips = images / mesure; images = 0; mesure = 0f; }
            if (!relie) return; if (nouveau) { nouveau = false; scene = page = etape = replique = ""; zone = -1; pret = false; if (voyage == "") Partir(); else Debuter(); }
            var j = Joueur.Instance; if (!j) return; var m = Menu.Instance; var x = Textes.Instance; var intro = Introduction.Instance;

            string e = intro && intro.Actuelle < Introduction.Etape.Devoilement ? intro.Actuelle.ToString() : ""; if (e != etape) { if (e == "Attente" && scene != "") Partir(); etape = e; Debut("etape").T("nom", e); Envoyer(); }
            string q = m && m.Ouvert ? m.Actuelle.ToString() : ""; if (q != page) { page = q; Debut("menu").T("page", q); Envoyer(); }
            pret = j.Pret && j.Origine; if (!pret) return;
            string ici = SceneManager.GetActiveScene().name; if (ici != scene || j.ZoneActive != zone) { scene = ici; zone = j.ZoneActive; Lieu(j); }
            string r = x ? x.Courante : ""; if (r != replique) { replique = r; if (r != "") foreach (var d in x.Toutes) if (d.id == r) { Debut("replique").T("id", r).T("voix", d.voix).T("texte", d.texte); Envoyer(); break; } }
            if (Time.unscaledTime < prochain) return; prochain = Time.unscaledTime + Pas; Etat(j);
        }

        /// <summary>Nouveau voyage : chaque partie a son numero.</summary>
        void Partir() { voyage = Guid.NewGuid().ToString("N").Substring(0, 8); debut = Time.realtimeSinceStartup; Debuter(); }
        void Debuter() { Debut("voyage").T("id", voyage).T("version", Application.version).T("appareil", Application.isEditor ? "editeur" : "casque"); Envoyer(); }

        /// <summary>Ce que contient la zone, dans le repere de la salle reelle : le plan du panneau est dessine avec.</summary>
        void Lieu(Joueur j)
        {
            Debut("lieu").T("scene", scene).N("zone", zone); s.Append(",\"objets\":["); int n = 0;
            foreach (var i in Interactif.Tous) { if (!i.isActiveAndEnabled || i.geste == Geste.Monter) continue; var p = j.Origine.InverseTransformPoint(i.Centre); if (n++ > 0) s.Append(','); s.Append("{\"n\":"); Texte(i.name); s.Append(",\"a\":"); Texte(i.action); s.Append(",\"g\":"); Texte(i.geste.ToString()); s.Append(",\"x\":").Append(Nombre(p.x)).Append(",\"y\":").Append(Nombre(p.y)).Append(",\"z\":").Append(Nombre(p.z)).Append('}'); }
            s.Append("],\"dalles\":["); n = 0;
            foreach (var t in FindObjectsByType<Teleporteur>(FindObjectsSortMode.None)) { if (t.zoneDepart != zone || t.arriveeSeule) continue; var p = j.Origine.InverseTransformPoint(t.transform.position); if (n++ > 0) s.Append(','); s.Append("{\"vers\":"); Texte(t.scene); s.Append(",\"x\":").Append(Nombre(p.x)).Append(",\"z\":").Append(Nombre(p.z)).Append('}'); }
            s.Append(']'); Envoyer();
        }

        void Etat(Joueur j)
        {
            var o = j.Origine; var io = Quaternion.Inverse(o.rotation); var avant = io * j.tete.forward; var p = o.InverseTransformPoint(j.tete.position); string tenu = "", vise = "";
            foreach (var i in Interactif.Tous) if (i.Tenu) { tenu = i.name; break; } if (Interactions.Instance && Interactions.Instance.Regarde) vise = Interactions.Instance.Regarde.name;
            Debut("etat").P("p", p).P("r", avant).N("ips", Mathf.Round(ips)).N("noir", j.Obscurite); if (tenu != "") T("tenu", tenu); if (vise != "") T("vise", vise);
            foreach (var (nom, h) in new[] { ("mg", j.mainGauche), ("md", j.mainDroite) }) if (h && h.TryGetComponent<Main>(out var m) && m.Visible) P(nom, o.InverseTransformPoint(m.PoseTenue.position));
            if (SystemInfo.batteryLevel >= 0f) N("bat", SystemInfo.batteryLevel); if (Sons.Instance) T("son", Sons.Instance.LieuActif); Envoyer(); tete = p;
        }

        // ---------------------------------------------------------------- Reseau, dans son propre fil

        void Reseau()
        {
            while (!fini)
            {
                try { if (!Parler(IPAddress.Loopback)) { var pc = Chercher(); if (pc != null) Parler(pc); } } catch (Exception) { }      // pas de PC : on reessaie, sans bruit
                relie = false; while (file.TryDequeue(out _)) { } for (int k = 0; k < 30 && !fini; k++) Thread.Sleep(100);
            }
        }

        /// <summary>Un appel sur le reseau : « OUTREVOIX ? ». Le panneau repond, et donne ainsi son adresse.</summary>
        static IPAddress Chercher()
        {
            using var u = new UdpClient(); u.EnableBroadcast = true; u.Client.ReceiveTimeout = 1200; var q = Encoding.ASCII.GetBytes(Question); u.Send(q, q.Length, new IPEndPoint(IPAddress.Broadcast, Port));
            var de = new IPEndPoint(IPAddress.Any, 0); try { return Encoding.ASCII.GetString(u.Receive(ref de)) == Reponse ? de.Address : null; } catch (SocketException) { return null; }
        }

        bool Parler(IPAddress a)
        {
            using var c = new TcpClient { NoDelay = true, SendTimeout = 2000 }; try { if (!c.ConnectAsync(a, Port).Wait(900)) return false; } catch (Exception) { return false; }
            using var f = c.GetStream(); f.ReadTimeout = 2000;
            // Le panneau salue : on ne parle pas a un autre programme qui ecouterait le meme port. Avec « adb reverse », le port repond meme sans panneau.
            var mot = new byte[Reponse.Length]; int lu = 0; try { while (lu < mot.Length) { int n = f.Read(mot, lu, mot.Length - lu); if (n <= 0) return false; lu += n; } } catch (Exception) { return false; } if (Encoding.ASCII.GetString(mot) != Reponse) return false;
            nouveau = true; relie = true; var rien = Encoding.UTF8.GetBytes("\n"); int calme = 0;
            while (!fini)
            {
                if (!file.TryDequeue(out var l)) { Thread.Sleep(15); if (++calme > 130) { calme = 0; f.Write(rien, 0, 1); } continue; }
                calme = 0; var b = Encoding.UTF8.GetBytes(l + "\n"); f.Write(b, 0, b.Length);
            }
            return true;
        }
    }
}
