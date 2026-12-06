#!/usr/bin/env python3
"""Construit app/index.html à partir de src/BelRekot.html.

    python3 build.py

Le source (src/BelRekot.html) est commenté pour être lu et modifié. Le fichier distribué
(app/index.html) est plus léger : on retire les commentaires de documentation et les
bannières de section, puis on ajoute l'en-tête PWA (manifeste, icône, couleur) et
l'enregistrement du service worker (marche hors ligne).
Aucune dépendance : Python 3 seulement.
"""
import os
import re

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, "src", "BelRekot.html")
SORTIE = os.path.join(ICI, "app", "index.html")

ENTETE = (
    '<!doctype html><html lang="ht"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
    '<!-- FICHIER GÉNÉRÉ par build.py : ne pas modifier ici, éditer src/BelRekot.html puis relancer build.py -->'
    '<meta name="theme-color" content="#2f7d4f"><link rel="manifest" href="manifest.webmanifest">'
    '<link rel="apple-touch-icon" href="icon-192.png">'
    '<style>[hidden]{display:none!important}body{margin:0}img{max-width:100%}</style>'
)
SW = ('<script>if("serviceWorker"in navigator&&location.protocol.indexOf("http")===0)'
      '(()=>{const had=!!navigator.serviceWorker.controller;navigator.serviceWorker.addEventListener("controllerchange",()=>{try{if(had&&!sessionStorage.getItem("swr")){sessionStorage.setItem("swr","1");location.reload()}}catch(e){}});'
      'navigator.serviceWorker.register("sw.js",{updateViaCache:"none"}).then(r=>r.update()).catch(()=>{})})();</script></html>')


def alleger(html):
    """Retire les commentaires de documentation (toujours seuls sur leurs lignes) et le grand commentaire d'en-tête."""
    html = re.sub(r"\A<!--.*?-->\n", "", html, count=1, flags=re.S)           # en-tête du fichier
    html = re.sub(r"^/\* ═+\n.*?═+ \*/\n", "", html, flags=re.S | re.M)       # bannières de section
    html = re.sub(r"^/\*\*.*?\*/\n", "", html, flags=re.M)                     # /** doc d'une fonction */
    html = re.sub(r"^/\* ---- .*?\*/\n", "", html, flags=re.S | re.M)          # bannière courte (voix)
    return html


def construire():
    """Retourne (source, sortie) : le HTML distribué tel que build.py le produit."""
    with open(SRC, encoding="utf-8") as f:
        source = f.read()
    return source, ENTETE + "\n" + alleger(source) + SW


def main():
    source, sortie = construire()
    with open(SORTIE, "w", encoding="utf-8") as f:
        f.write(sortie)
    print(f"src {len(source) // 1024} Ko -> app/index.html {len(sortie) // 1024} Ko")


if __name__ == "__main__":
    main()
