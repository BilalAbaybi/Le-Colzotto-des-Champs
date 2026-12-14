#!/usr/bin/env python3
"""Prévient Bing, Yandex et les autres moteurs IndexNow que des pages ont changé.

Usage (après un git push, une fois le site en ligne) :
  python indexnow.py            pages du sitemap modifiées aujourd'hui
  python indexnow.py --all      toutes les pages du sitemap
  python indexnow.py /recette   seulement les adresses indiquées

La clé est le fichier <clé>.txt à la racine du site : il doit rester publié.
Google n'utilise pas IndexNow : pour Google, passer par la Search Console.
"""
import datetime, glob, json, os, re, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
HOST = "lecolzottodeschamps.fr"
BASE = "https://" + HOST

def key():
    files = [f for f in glob.glob(os.path.join(ROOT, "*.txt")) if re.fullmatch(r"[0-9a-f]{32}\.txt", os.path.basename(f))]
    if len(files) != 1: raise SystemExit("Clé IndexNow introuvable (un seul fichier <32 caractères hexa>.txt attendu à la racine).")
    return os.path.basename(files[0])[:-4]

def sitemap_urls(since=None):
    xml = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    rows = re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", xml)
    return [u for u, d in rows if since is None or d >= since]

def main(args):
    if "--all" in args: urls = sitemap_urls()
    elif args: urls = [a if a.startswith("http") else BASE + a for a in args]
    else: urls = sitemap_urls(datetime.date.today().isoformat())
    if not urls: return print("Aucune page modifiée aujourd'hui : rien à envoyer (utilisez --all pour tout envoyer).")
    k = key()
    body = json.dumps({"host": HOST, "key": k, "keyLocation": f"{BASE}/{k}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: status = r.status
    except urllib.error.HTTPError as e: status = e.code
    meaning = {200: "accepté", 202: "reçu, clé en cours de vérification", 400: "requête invalide", 403: "clé refusée (fichier de clé introuvable en ligne ?)",
               422: "adresses refusées (hors du domaine ?)", 429: "trop de requêtes, réessayer plus tard"}
    print(f"IndexNow : HTTP {status} ({meaning.get(status, 'réponse inattendue')}) pour {len(urls)} adresse(s) :")
    for u in urls: print("  " + u)
    return 0 if status in (200, 202) else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
