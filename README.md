# Le Colzotto des Champs

Site statique (HTML + CSS + un peu de JS), prêt pour **GitHub Pages**. Les pages sont générées par `build.py` (Python 3.8+, aucune dépendance).

## Modifier le site

1. Modifier le contenu dans `src/pages/<page>.html` (ou la recette, la FAQ, le quiz et les titres/descriptions en haut de `build.py`).
2. Lancer :
   ```powershell
   python build.py
   ```
3. Les fichiers `*.html` à la racine, `404.html` et `sitemap.xml` sont régénérés : **ne pas les modifier à la main**.

Dans `src/pages`, quelques balises sont remplacées au build : `{{img name="…" alt="…"}}` (image responsive AVIF/WebP/JPG), `{{icon nom}}` (icône de `assets/icons.svg`), `{{breadcrumb}}`, `{{pager}}`, `{{ingredients}}`, `{{steps}}`, `{{faq}}`, `{{quiz}}`.

## Mettre en ligne sur GitHub Pages

1. Créer un dépôt public sur GitHub (ex. `colzotto`), puis y envoyer **le contenu de ce dossier** (à la racine du dépôt, pas dans un sous-dossier) :
   ```powershell
   git init
   git add .
   git commit -m "Site du colzotto des champs"
   git branch -M main
   git remote add origin https://github.com/VOTRE-COMPTE/colzotto.git
   git push -u origin main
   ```
2. Sur GitHub : **Settings → Pages → Build and deployment** : *Deploy from a branch*, branche `main`, dossier `/ (root)`.
3. Domaine : le fichier `CNAME` contient déjà `lecolzottodeschamps.fr`. Chez le registrar, créer :
   - 4 enregistrements **A** vers `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` ;
   - un **CNAME** `www` vers `VOTRE-COMPTE.github.io`.
4. Une fois le DNS validé, cocher **Enforce HTTPS** dans Settings → Pages.

Sans domaine personnalisé, supprimez `CNAME` et remplacez `https://lecolzottodeschamps.fr` par l'adresse GitHub Pages dans les pages, `sitemap.xml` et `robots.txt` (les URLs absolues servent aux balises canonical et au partage).

## Fichiers

| Fichier | Rôle |
|---|---|
| `build.py`, `src/pages/` | Générateur et contenu source des pages |
| `*.html` | Pages générées : `/recette` sert `recette.html` (URLs propres de GitHub Pages) |
| `assets/style.css` | Design system unique (couleurs, typographie, composants). Minifié et intégré dans chaque page au build : relancer `python build.py` après chaque modification |
| `assets/fonts/` | Polices auto-hébergées Instrument Serif et Figtree (licence OFL) |
| `assets/icons.svg` | Icônes du site |
| `assets/consent.js` | Bandeau cookies et Google Analytics (après consentement) |
| `assets/site.js` | Menu mobile, animations, sommaire, portions, minuteurs, quiz |
| `assets/img/` | Photos en AVIF, WebP et JPG, en 4 largeurs chacune |
| `sitemap.xml`, `robots.txt` | Pour les moteurs de recherche |
| `llms.txt` | Résumé du site pour les assistants IA |
| `indexnow.py`, `<clé>.txt` | IndexNow : après une publication, `python indexnow.py` prévient Bing et Yandex des pages modifiées du jour (`--all` pour tout envoyer). Le fichier de clé doit rester en ligne |
| `google*.html`, `yandex_*.html` | Fichiers de validation Search Console et Yandex Webmaster : ne pas supprimer |
| `404.html` | Page d'erreur (servie automatiquement par GitHub Pages) |
| `.nojekyll` | Désactive Jekyll : déploiement plus rapide, fichiers servis tels quels |
| `favicon.ico`, `favicon-96.png`, `apple-touch-icon.png`, `site.webmanifest` | Icônes (tirées du logo) et appli installable |
| `assets/img/logo-*` | Logo officiel : pastille de l'en-tête et version complète (Schema.org) |

## Règles à respecter quand on modifie le site

- **Liens internes** : toujours `/recette`, jamais `recette.html` (une seule URL par page = pas de contenu dupliqué).
- **Nouvelle page** : créer `src/pages/ma-page.html`, ajouter une entrée dans `PAGES` (titre ≤ 60 caractères, description ≤ 155) et, si besoin, dans `NAV` de `build.py`, puis lancer `python build.py` : head, JSON-LD et sitemap sont générés.
- **Un seul `<h1>`** par page, puis des `<h2>` / `<h3>` dans l'ordre.
- **Images** : toujours un `alt` descriptif, `width`/`height`, `loading="lazy"` sauf pour la première image visible. Ne jamais publier une photo de plusieurs Mo : redimensionner à 1600 px max et convertir en AVIF/WebP.
- **Date** : modifier `MODIFIED` et `MODIFIED_FR` en haut de `build.py` à chaque mise à jour de contenu (JSON-LD, pied de page, sitemap et cache des fichiers suivent).

## Après la mise en ligne (indispensable pour le référencement)

1. **Google Search Console** (search.google.com/search-console) : ajouter la propriété *Domaine*, valider par DNS, puis **Sitemaps → `sitemap.xml`**, et **Inspection d'URL → Demander l'indexation** pour chaque page.
2. **Bing Webmaster Tools** : importer depuis Search Console (Bing alimente aussi DuckDuckGo, Ecosia, Qwant et ChatGPT Search).
3. Tester la recette avec le **Test des résultats enrichis** de Google (search.google.com/test/rich-results) et le site avec **PageSpeed Insights** (pagespeed.web.dev).
4. **Liens entrants** : mettre l'URL du site dans la bio Instagram, et obtenir des liens depuis d'autres sites (site du projet, de l'école, annuaires). C'est le levier le plus puissant pour passer 1er.
