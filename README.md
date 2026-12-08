# Le Colzotto des Champs

Site statique (HTML + CSS + un petit JS), sans dépendance ni étape de build : prêt pour **GitHub Pages**.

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
| `*.html` | Une page par URL : `/recette` sert `recette.html` (URLs propres de GitHub Pages) |
| `assets/style.css` | Feuille de style unique pour tout le site |
| `assets/site.js` | Menu mobile, calcul des portions, minuteur, quiz |
| `assets/img/` | Photos en AVIF, WebP et JPG, en 4 largeurs chacune |
| `sitemap.xml`, `robots.txt` | Pour les moteurs de recherche |
| `404.html` | Page d'erreur (servie automatiquement par GitHub Pages) |
| `.nojekyll` | Désactive Jekyll : déploiement plus rapide, fichiers servis tels quels |
| `favicon.svg`, `apple-touch-icon.png`, `site.webmanifest` | Icônes et appli installable |

## Règles à respecter quand on modifie le site

- **Liens internes** : toujours `/recette`, jamais `recette.html` (une seule URL par page = pas de contenu dupliqué).
- **Nouvelle page** : copier une page existante, changer `<title>` (≤ 60 caractères), `meta description` (≤ 155), `canonical`, `og:url`, le JSON-LD, puis l'ajouter au `sitemap.xml` et aux menus.
- **Un seul `<h1>`** par page, puis des `<h2>` / `<h3>` dans l'ordre.
- **Images** : toujours un `alt` descriptif, `width`/`height`, `loading="lazy"` sauf pour la première image visible. Ne jamais publier une photo de plusieurs Mo : redimensionner à 1600 px max et convertir en AVIF/WebP.
- **Date** : mettre à jour `dateModified` (JSON-LD), le pied de page et `<lastmod>` du sitemap à chaque modification de contenu.

## Après la mise en ligne (indispensable pour le référencement)

1. **Google Search Console** (search.google.com/search-console) : ajouter la propriété *Domaine*, valider par DNS, puis **Sitemaps → `sitemap.xml`**, et **Inspection d'URL → Demander l'indexation** pour chaque page.
2. **Bing Webmaster Tools** : importer depuis Search Console (Bing alimente aussi DuckDuckGo, Ecosia, Qwant et ChatGPT Search).
3. Tester la recette avec le **Test des résultats enrichis** de Google (search.google.com/test/rich-results) et le site avec **PageSpeed Insights** (pagespeed.web.dev).
4. **Liens entrants** : mettre l'URL du site dans la bio Instagram, et obtenir des liens depuis d'autres sites (site du projet, de l'école, annuaires). C'est le levier le plus puissant pour passer 1er.
5. Compléter les `À COMPLÉTER` (mentions légales, crédits photos, sources sur la Beauce) : la transparence compte dans l'évaluation de la qualité (E-E-A-T).
