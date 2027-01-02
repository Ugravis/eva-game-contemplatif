#!/bin/bash
# Double-cliquer pour ouvrir le panneau : serveur, image du casque (scrcpy) et page web.
cd "$(dirname "$0")" || exit 1
for c in node adb scrcpy; do command -v $c >/dev/null || { echo "Il manque « $c ». Installer avec : brew install ${c/adb/--cask android-platform-tools}"; MANQUE=1; }; done
command -v node >/dev/null || exit 1
node serveur.mjs & SERVEUR=$!
trap 'kill $SERVEUR 2>/dev/null' EXIT
if [ -z "$MANQUE" ]; then
  echo "Brancher le casque en USB et accepter le débogage dans le casque (30 s au plus)…"
  for i in $(seq 1 30); do [ "$(adb get-state 2>/dev/null)" = device ] && break; sleep 1; done
  if [ "$(adb get-state 2>/dev/null)" = device ]; then
    adb reverse tcp:47800 tcp:47800 >/dev/null      # les données passent aussi par le câble : aucun Wi-Fi nécessaire
    # Un seul œil. Autre casque : mesurer avec « scrcpy » seul, puis lancer CADRE=largeur:hauteur:x:y ./lancer.command
    scrcpy --crop="${CADRE:-1600:900:2017:510}" --max-size=1600 --video-bit-rate=12M --max-fps=60 --no-audio --no-control --window-title="Casque Outrevoix" >/dev/null 2>&1 &
  else echo "Pas de casque en USB : les données arriveront par le Wi-Fi, sans l'image."; fi
fi
sleep 1; open "http://localhost:4780"
echo "Panneau ouvert. Fermer cette fenêtre pour tout arrêter."; wait $SERVEUR
