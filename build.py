#!/usr/bin/env python3
"""Générateur du site Le Colzotto des Champs (Python 3.8+, aucune dépendance).

Usage :  python build.py
- Le contenu de chaque page est dans src/pages/<page>.html
- En-tête, pied de page, <head>, données structurées, sitemap : générés ici.
- La recette, la FAQ et le quiz sont définis une seule fois ci-dessous :
  le HTML visible et les données Schema.org restent ainsi toujours identiques.
Les fichiers .html à la racine sont générés : ne les modifiez pas à la main.
"""
import functools, html, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://lecolzottodeschamps.fr"
SITE = "Le Colzotto des Champs"
PUBLISHED, MODIFIED, MODIFIED_FR = "2026-11-30", "2026-12-14", "14 décembre 2026"
INSTAGRAM = "https://www.instagram.com/lecolzottodeschamps/"
AUTHOR = "Bilal Abaybi"
OG_IMAGE = BASE + "/assets/img/og-colzotto-des-champs.jpg"
esc = lambda s: html.escape(s, quote=True)
AUTHOR_NODE = {"@type": "Person", "name": AUTHOR, "url": BASE + "/mentions-legales"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
def date_fr(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{'1er' if d == 1 else d} {MOIS[m - 1]} {y}"

# --------------------------------------------------------------------------
# Pages : (fichier, titre <title>, meta description, libellé, navigation)
# --------------------------------------------------------------------------
PAGES = {
    "index": dict(title="Le colzotto des champs : blé crémeux inspiré de la Beauce",
                  desc="Le colzotto des champs : blé crémeux façon risotto, champignons, oignons et huile de colza. Recette, concept et inspiration beauceronne d’un plat imaginaire.",
                  label="Accueil"),
    "decouvrir": dict(title="Qu’est-ce que le colzotto des champs ? Le concept",
                      desc="Qu’est-ce que le colzotto des champs ? Origine du nom, composition, différences avec le risotto, rôle du blé et de l’huile de colza dans cette création fictive.",
                      label="Le concept", prev="index", next="recette"),
    "recette": dict(title="Colzotto des champs : recette du risotto de blé au colza",
                    desc="Recette du colzotto des champs pour 4 : risotto de blé précuit, champignons, oignons et huile de colza. Ingrédients, étapes, minuteur et variantes. Prêt en 40 min.",
                    label="La recette", prev="decouvrir", next="beauce"),
    "beauce": dict(title="La Beauce : paysages, blé et colza, sources et inspirations",
                   desc="La Beauce réelle : plateau agricole, champs de blé et de colza, saisons et chiffres sourcés. Ce qui est vrai, et ce qui relève de l’imagination du colzotto.",
                   label="La Beauce", prev="recette", next="jeu"),
    "jeu": dict(title="Quiz du colzotto : vrai ou faux sur le plat et la Beauce",
                desc="Testez vos connaissances sur le colzotto des champs et la Beauce avec un quiz vrai ou faux de sept questions. Gratuit, sans inscription, réponses expliquées.",
                label="Quiz", prev="beauce", next="faq"),
    "faq": dict(title="FAQ du colzotto des champs : toutes les réponses",
                desc="Questions fréquentes sur le colzotto des champs : définition, ingrédients, préparation, gluten, végétarien, lien avec la Beauce, origine du nom et projet.",
                label="FAQ", prev="jeu"),
    "risotto-de-ble": dict(title="Risotto de blé : quel blé choisir, cuisson et astuces",
                           desc="Comment faire un risotto de blé : quel blé choisir, quantité de bouillon, temps de cuisson, méthode en 5 étapes et astuces pour une texture crémeuse.",
                           label="Risotto de blé", prev="recette", next="huile-de-colza", guide=True,
                           headline="Risotto de blé : la méthode pas à pas"),
    "huile-de-colza": dict(title="Cuisiner avec l’huile de colza : cuisson, goût, idées",
                           desc="Huile de colza vierge ou raffinée, peut-on la chauffer, quel goût, idées d’utilisation, oméga-3 et conservation : le guide pour bien cuisiner avec.",
                           label="L’huile de colza", prev="risotto-de-ble", next="variantes", guide=True,
                           headline="Cuisiner avec l’huile de colza"),
    "variantes": dict(title="Variantes du colzotto : sans gluten, vegan, de saison",
                      desc="Adapter le colzotto : version sans gluten, vegan, sans champignons ou sans vin, idées de saison et restes, avec un tableau des substitutions.",
                      label="Variantes", prev="huile-de-colza", next="faq", guide=True,
                      headline="Variantes et substitutions du colzotto"),
    "mentions-legales": dict(title="Mentions légales | Le colzotto des champs",
                             desc="Mentions légales du site Le colzotto des champs : éditeur, hébergeur, cookies et mesure d’audience, crédits des images.",
                             label="Mentions légales"),
    "collab": dict(title="Édition Hypersport du colzotto : partenariat imaginaire",
                   desc="Page parodique : l’Édition Hypersport du colzotto des champs, un partenariat imaginaire avec l’automobile de luxe. Aucun lien réel avec la marque citée.",
                   label="Édition Hypersport", noindex=True),
}
GUIDE_IMAGES = {"risotto-de-ble": "cuisson-ble-sauteuse-1600", "huile-de-colza": "champ-colza-fleurs-1600", "variantes": "ingredients-colzotto-1600"}
NAV = [("decouvrir", "Le concept"), ("recette", "La recette"), ("beauce", "La Beauce"), ("jeu", "Quiz"), ("faq", "FAQ")]
REDIRECTS = {"le-plat": "decouvrir", "atelier": "recette", "carnet": "index"}  # anciennes URLs

def path(slug): return "/" if slug == "index" else "/" + slug
def url(slug): return BASE + path(slug)

# --------------------------------------------------------------------------
# Données : recette, FAQ, quiz
# --------------------------------------------------------------------------
SERVINGS = 4
# (quantité pour 4, unité singulier, unité pluriel, ingrédient, texte Schema.org)
INGREDIENTS = [
    (300, "g", "g", "de blé tendre précuit", "300 g de blé tendre précuit"),
    (400, "g", "g", "de champignons de Paris", "400 g de champignons de Paris"),
    (2, "", "", "oignons|oignon", "2 oignons"),
    (1, "litre", "litres", "de bouillon de légumes chaud", "1 litre de bouillon de légumes chaud"),
    (4, "c. à soupe", "c. à soupe", "d’huile de colza", "4 cuillères à soupe d’huile de colza"),
    (15, "cl", "cl", "de vin blanc sec (facultatif)", "15 cl de vin blanc sec (facultatif)"),
    (None, "", "", "Sel, poivre, persil frais (facultatif)", "Sel, poivre et persil frais (facultatif)"),
]
STEPS = [
    ("Préparer", "Émincer finement les oignons. Nettoyer et trancher les champignons.", None),
    ("Faire fondre", "Dans la sauteuse, faire revenir les oignons dans 2 c. à soupe d’huile de colza, 5 minutes à feu doux.", 300),
    ("Nacrer le blé", "Ajouter le blé et le remuer 2 minutes pour bien l’enrober.", 120),
    ("Cuire comme un risotto", "Verser le vin blanc et le laisser évaporer, puis ajouter le bouillon louche par louche en remuant, pendant environ 20 minutes.", 1200),
    ("Poêler les champignons", "Pendant ce temps, saisir les champignons à la poêle, sans huile en plus, jusqu’à ce qu’ils dorent.", None),
    ("Finir et servir", "Incorporer les champignons. Hors du feu, ajouter le reste d’huile de colza, saler, poivrer et servir aussitôt.", None),
]
FAQ = [
    ("Le plat", [
        ("Qu’est-ce que le colzotto des champs ?", "Le colzotto des champs est un plat imaginaire de blé crémeux, cuisiné à la manière d’un risotto, avec des champignons, des oignons et de l’huile de colza."),
        ("Le colzotto est-il une véritable spécialité beauceronne ?", "Non. C’est une création fictive, inventée pour un projet pédagogique. Elle s’inspire de la Beauce mais n’appartient à aucune tradition locale."),
        ("D’où vient le nom colzotto ?", "C’est un mot-valise formé de « colza » et « risotto »."),
        ("Le colzotto, est-ce la même chose que l’orzotto ?", "Non. L’orzotto est un plat italien cuisiné avec de l’orge perlé. Le colzotto des champs est une création imaginaire à base de blé tendre et d’huile de colza, préparée selon la même technique que le risotto."),
        ("Pourquoi utiliser du blé ?", "Le blé remplace le riz et donne une mâche plus marquée. C’est aussi la céréale la plus associée à la Beauce."),
        ("Quel est le lien entre le colzotto et la Beauce ?", "La Beauce est une grande plaine de blé et de colza. Ces deux cultures inspirent le plat, mais il n’en est pas issu historiquement."),
    ]),
    ("La recette", [
        ("Quels sont les ingrédients du colzotto ?", "Du blé, des champignons, des oignons et de l’huile de colza, avec du bouillon de légumes, du sel et du poivre. Le vin blanc est facultatif."),
        ("Comment préparer un colzotto ?", "Faites revenir les oignons, enrobez le blé, ajoutez le bouillon louche par louche pendant environ 20 minutes, incorporez les champignons poêlés, puis finissez avec l’huile de colza. Les étapes détaillées sont dans la recette complète."),
        ("Combien de temps faut-il pour préparer un colzotto ?", "Comptez environ 40 minutes pour 4 personnes : 15 minutes de préparation et 25 minutes de cuisson."),
        ("Le colzotto est-il végétarien ?", "Oui, la recette de base ne contient ni viande ni poisson, à condition d’utiliser un bouillon de légumes."),
        ("Le colzotto contient-il du gluten ?", "Oui. Le blé contient du gluten, donc ce plat ne convient pas aux personnes cœliaques ou intolérantes au gluten. Des variantes sans gluten existent, avec du riz ou du sarrasin."),
        ("Peut-on remplacer le blé par du riz ?", "On peut cuisiner un risotto avec du riz, mais ce ne serait plus un colzotto : le blé est l’ingrédient qui lie le plat à la Beauce. D’autres céréales sont proposées dans les variantes."),
        ("Quelle huile de colza choisir ?", "Choisissez une huile de colza alimentaire, de préférence vierge, et ajoutez-la surtout en fin de préparation pour préserver son goût. Plus de détails dans le guide de l’huile de colza."),
    ]),
    ("Le projet", [
        ("Qui a créé le colzotto des champs ?", "C’est une création pédagogique. L’éditeur du site est indiqué dans les mentions légales."),
        ("Y a-t-il un jeu sur le colzotto ?", "Oui, un quiz vrai ou faux de sept questions permet de tester ses connaissances sur le plat et la Beauce."),
    ]),
]
FAQ_LINKS = {"Comment préparer un colzotto ?": ("la recette complète", "/recette"),
             "Qui a créé le colzotto des champs ?": ("les mentions légales", "/mentions-legales"),
             "Y a-t-il un jeu sur le colzotto ?": ("un quiz vrai ou faux", "/jeu"),
             "Le colzotto contient-il du gluten ?": ("variantes sans gluten", "/variantes"),
             "Quelle huile de colza choisir ?": ("guide de l’huile de colza", "/huile-de-colza"),
             "Peut-on remplacer le blé par du riz ?": ("variantes", "/variantes")}
QUIZ = [
    ("f", "Le colzotto des champs est une spécialité traditionnelle de la Beauce.", "C’est une création fictive, imaginée pour un projet pédagogique."),
    ("v", "Le mot « colzotto » associe « colza » et « risotto ».", "C’est un mot-valise qui rappelle l’huile de colza et la cuisson façon risotto."),
    ("f", "La recette du colzotto est faite avec du riz.", "Elle utilise du blé tendre précuit à la place du riz."),
    ("v", "Une partie de l’huile de colza est ajoutée hors du feu, en finition.", "Elle garde ainsi son goût végétal, sans cuisson forte."),
    ("f", "La Beauce est une région de montagnes.", "C’est une vaste plaine agricole du Bassin parisien."),
    ("v", "Le colza est cultivé notamment pour ses graines, dont on tire une huile.", "Les graines de colza servent à produire l’huile de colza."),
    ("f", "Le colzotto convient aux personnes qui évitent le gluten.", "Le blé contient du gluten : le plat ne convient pas aux personnes cœliaques."),
]

# --------------------------------------------------------------------------
# Composants HTML
# --------------------------------------------------------------------------
def icon(name, cls="i"):
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="/assets/icons.svg#{name}"/></svg>'

BRAND_MARK = ('<picture><source type="image/webp" srcset="/assets/img/logo-mark.webp">'
              '<img src="/assets/img/logo-mark.png" alt="" width="128" height="128" decoding="async"></picture>')

def brand():
    return f'<a class="brand" href="/" aria-label="{SITE}, retour à l’accueil">{BRAND_MARK}<span class="brand__name"><b>Le colzotto</b><em>des champs</em></span></a>'

IMAGES = {  # nom : (largeurs disponibles, largeur, hauteur)
    "hero-colzotto-des-champs": ([640, 800, 1024, 1600, 2048], 2048, 1529),
}
DEFAULT_IMG = ([480, 800, 1200, 1600], 1600, 900)

def picture(name, alt, sizes="(min-width:1240px) 600px, (min-width:900px) 50vw, 100vw", eager=False):
    widths, w, h = IMAGES.get(name, DEFAULT_IMG)
    srcset = lambda ext: ", ".join(f"/assets/img/{name}-{x}.{ext} {x}w" for x in widths)
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    fallback = widths[2]
    return (f'<picture><source type="image/avif" srcset="{srcset("avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{srcset("webp")}" sizes="{sizes}">'
            f'<img src="/assets/img/{name}-{fallback}.jpg" srcset="{srcset("jpg")}" sizes="{sizes}" alt="{esc(alt)}" width="{w}" height="{h}" {load}></picture>')

def link_answer(q, a):
    if q in FAQ_LINKS:
        label, href = FAQ_LINKS[q]
        if label in a:
            return esc(a).replace(esc(label), f'<a href="{href}">{esc(label)}</a>')
    return esc(a)

def faq_html(groups=None, limit=None, headings=True):
    out = []
    for gname, items in FAQ:
        if groups and gname not in groups: continue
        body = "".join(f'<details><summary>{esc(q)}</summary><div class="answer"><p>{link_answer(q, a)}</p></div></details>' for q, a in items[:limit])
        if headings:
            gid = re.sub(r"[^a-z]+", "-", gname.lower().replace("é", "e")).strip("-")
            out.append(f'<section class="faq-group reveal" aria-labelledby="{gid}"><h2 id="{gid}">{esc(gname)}</h2><div class="faq">{body}</div></section>')
        else:
            out.append(body)
    return "".join(out) if headings else f'<div class="faq">{"".join(out)}</div>'

def faq_pick(questions):
    allq = {q: a for _, items in FAQ for q, a in items}
    return '<div class="faq">' + "".join(f'<details><summary>{esc(q)}</summary><div class="answer"><p>{link_answer(q, allq[q])}</p></div></details>' for q in questions) + "</div>"

def ingredients_html():
    li = []
    for qty, us, up, name, _ in INGREDIENTS:
        if qty is None:
            li.append(f'<li><label><input type="checkbox"><span>{esc(name)}</span></label></li>')
            continue
        if "|" in name:  # ingrédient sans unité : pluriel|singulier
            plural, single = name.split("|")
            label = f'<b data-qty="{qty}">{qty}</b> <span data-unit data-one="{single}" data-many="{plural}">{plural if qty > 1 else single}</span>'
        else:
            unit = up if qty > 1 else us
            label = f'<b data-qty="{qty}">{qty}</b> <span data-unit data-one="{esc(us)}" data-many="{esc(up)}">{esc(unit)}</span> {esc(name)}'
        li.append(f'<li><label><input type="checkbox"><span>{label}</span></label></li>')
    return '<ul class="checklist" id="ingredient-list">' + "".join(li) + "</ul>"

def steps_html():
    out = []
    for i, (title, text, seconds) in enumerate(STEPS, 1):
        timer = ""
        if seconds:
            m = seconds // 60
            timer = (f'<div class="timer"><button class="btn btn--sm btn--ghost" type="button" data-timer="{seconds}">'
                     f'{icon("timer")}<span>Minuteur {m} min</span></button><output aria-live="polite"></output></div>')
        out.append(f'<li id="etape-{i}"><h3>{esc(title)}</h3><p>{esc(text)}</p>{timer}'
                   f'<button class="step-toggle" type="button" aria-pressed="false">Marquer comme fait</button></li>')
    return '<ol class="steps">' + "".join(out) + "</ol>"

def quiz_html():
    items = "".join(f'<li data-answer="{a}"><p class="q">{esc(q)}</p><p class="ex"><strong>{"Vrai" if a == "v" else "Faux"}.</strong> {esc(ex)}</p></li>' for a, q, ex in QUIZ)
    return (f'<ol class="quiz-list">{items}</ol>'
            '<div class="quiz" id="quiz" hidden><div class="quiz__top"><span data-quiz-step></span><span data-quiz-score></span></div>'
            '<div class="progress" aria-hidden="true"><span></span></div><div data-quiz-body aria-live="polite"></div></div>')

def byline(slug):
    d = lastmod(slug)
    return (f'<p class="byline">Par <a href="/mentions-legales">{esc(AUTHOR)}</a>, créateur du projet'
            f' · Mis à jour le <time datetime="{d}">{date_fr(d)}</time></p>')

def pager(meta):
    out = []
    if meta.get("prev"):
        p = meta["prev"]
        out.append(f'<a class="prev" href="{path(p)}"><small>{icon("arrow-left")} Précédent</small><span>{esc(PAGES[p]["label"])}</span></a>')
    if meta.get("next"):
        n = meta["next"]
        out.append(f'<a class="next" href="{path(n)}"><small>Suivant {icon("arrow-right")}</small><span>{esc(PAGES[n]["label"])}</span></a>')
    return f'<nav class="pager" aria-label="Pages précédente et suivante">{"".join(out)}</nav>' if out else ""

def breadcrumb(slug):
    return (f'<nav class="breadcrumb" aria-label="Fil d’Ariane"><ol><li><a href="/">Accueil</a></li>'
            f'<li aria-current="page">{esc(PAGES[slug]["label"])}</li></ol></nav>')

# --------------------------------------------------------------------------
# Gabarit
# --------------------------------------------------------------------------
def header(slug):
    cur = lambda s: ' aria-current="page"' if s == slug else ""
    desktop = "".join(f'<li><a href="{path(s)}"{cur(s)}>{t}</a></li>' for s, t in NAV)
    mobile = "".join(f'<li><a href="{path(s)}"{cur(s)}>{t}</a></li>' for s, t in [("index", "Accueil")] + NAV)
    cta = ("/jeu", "Faire le quiz") if slug == "recette" else ("/recette", "Voir la recette")
    return f'''<a class="skip" href="#contenu">Aller au contenu</a>
<header class="site-header" id="top"><div class="container site-header__bar">{brand()}
<nav class="nav" aria-label="Navigation principale"><ul>{desktop}</ul></nav>
<div class="header-actions"><a class="btn btn--sm" href="{cta[0]}">{cta[1]}</a><button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu-mobile" aria-label="Ouvrir le menu"><span></span></button></div></div></header>
<div class="mobile-nav" id="menu-mobile" aria-label="Menu"><nav aria-label="Navigation mobile"><ul>{mobile}</ul></nav>
<a class="btn" href="{cta[0]}">{cta[1]} {icon("arrow-right", "i i--move")}</a>
<p class="mobile-nav__foot"><a class="social" href="{INSTAGRAM}" target="_blank" rel="me noopener">{icon("instagram")} Suivre le projet sur Instagram</a></p></div>'''

def footer():
    explore = "".join(f'<li><a href="{path(s)}">{t}</a></li>' for s, t in NAV[:3])
    return f'''<footer class="site-footer"><div class="container"><div class="footer-grid">
<div>{brand()}<p>Un blé crémeux façon risotto, aux champignons, oignons et huile de colza. Une recette imaginaire inspirée des plaines de la Beauce.</p></div>
<div><p class="footer-title">Explorer</p><ul>{explore}</ul></div>
<div><p class="footer-title">Guides</p><ul><li><a href="/risotto-de-ble">Risotto de blé</a></li><li><a href="/huile-de-colza">Cuisiner l’huile de colza</a></li><li><a href="/variantes">Variantes et substitutions</a></li></ul></div>
<div><p class="footer-title">Aller plus loin</p><ul><li><a href="/jeu">Le quiz</a></li><li><a href="/faq">Questions fréquentes</a></li><li><a href="/collab">Édition Hypersport (parodie)</a></li></ul></div>
<div><p class="footer-title">Informations</p><ul><li><a href="/mentions-legales">Mentions légales</a></li><li><button class="link-btn" type="button" data-cookies>Gérer les cookies</button></li><li><a class="social" href="{INSTAGRAM}" target="_blank" rel="me noopener">{icon("instagram")} Instagram</a></li></ul></div>
</div><div class="footer-bottom"><p>© 2026 {SITE} · Projet pédagogique : le colzotto est une création culinaire imaginaire.</p><p>Mis à jour le <time datetime="{MODIFIED}">{MODIFIED_FR}</time></p></div></div></footer>
<button class="to-top" type="button" aria-label="Revenir en haut de la page">{icon("arrow-up")}</button>'''

def graph(slug, meta):
    u = url(slug)
    g = [
        {"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": SITE, "alternateName": ["Colzotto des champs", "Le colzotto", "Colzotto"],
         "description": "Le colzotto des champs : un plat imaginaire de blé crémeux façon risotto, inspiré de la Beauce.",
         "inLanguage": "fr-FR", "publisher": {"@id": BASE + "/#org"}},
        {"@type": "Organization", "@id": BASE + "/#org", "name": SITE, "url": BASE + "/",
         "logo": {"@type": "ImageObject", "url": BASE + "/assets/img/logo-colzotto-des-champs.jpg", "width": 800, "height": 597, "caption": "Le colzotto des champs, une idée née entre blé et colza"},
         "sameAs": [INSTAGRAM], "founder": {"@type": "Person", "name": AUTHOR}},
    ]
    page = {"@type": "FAQPage" if slug == "faq" else "WebPage", "@id": u + "#webpage", "url": u, "name": meta["title"],
            "description": meta["desc"], "isPartOf": {"@id": BASE + "/#site"}, "inLanguage": "fr-FR",
            "datePublished": PUBLISHED, "dateModified": lastmod(slug),
            "primaryImageOfPage": {"@type": "ImageObject", "url": BASE + "/assets/img/colzotto-des-champs-16x9.jpg", "width": 1200, "height": 675}}
    if slug == "index":
        page["about"] = {"@type": "Recipe", "@id": BASE + "/recette#recipe", "name": "Colzotto des champs", "url": BASE + "/recette"}
    else:
        page["breadcrumb"] = {"@id": u + "#breadcrumb"}
        g.append({"@type": "BreadcrumbList", "@id": u + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": meta["label"], "item": u}]})
    if slug == "faq":
        page["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, items in FAQ for q, a in items]
    g.insert(2, page)
    if meta.get("guide"):
        g.append({"@type": "Article", "@id": u + "#article", "headline": meta["headline"], "description": meta["desc"],
                  "image": [f"{BASE}/assets/img/{GUIDE_IMAGES[slug]}.jpg"], "inLanguage": "fr-FR",
                  "author": AUTHOR_NODE, "publisher": {"@id": BASE + "/#org"},
                  "datePublished": PUBLISHED, "dateModified": lastmod(slug),
                  "isPartOf": {"@id": u + "#webpage"}, "mainEntityOfPage": {"@id": u + "#webpage"}})
    if slug == "recette":
        g.append({"@type": "Recipe", "@id": u + "#recipe", "url": u, "inLanguage": "fr-FR", "name": "Colzotto des champs", "alternateName": ["Le colzotto", "Colzotto"],
                  "description": "Blé crémeux cuit façon risotto, aux champignons, oignons et huile de colza. Recette d’un plat imaginaire inspiré de la Beauce.",
                  "image": [f"{BASE}/assets/img/colzotto-des-champs-{t}.jpg" for t in ("1x1", "4x3", "16x9")],
                  "author": AUTHOR_NODE, "publisher": {"@id": BASE + "/#org"},
                  "datePublished": PUBLISHED, "dateModified": lastmod(slug),
                  "prepTime": "PT15M", "cookTime": "PT25M", "totalTime": "PT40M",
                  "recipeYield": [str(SERVINGS), f"{SERVINGS} personnes"], "recipeCategory": "Plat principal", "recipeCuisine": "Française",
                  "suitableForDiet": "https://schema.org/VegetarianDiet",
                  "keywords": "colzotto, colzotto des champs, risotto de blé, blé crémeux, huile de colza, champignons, recette végétarienne, Beauce",
                  "recipeIngredient": [i[4] for i in INGREDIENTS],
                  "recipeInstructions": [{"@type": "HowToStep", "position": n, "name": t, "text": x, "url": f"{u}#etape-{n}"} for n, (t, x, _) in enumerate(STEPS, 1)],
                  "isPartOf": {"@id": u + "#webpage"}, "mainEntityOfPage": {"@id": u + "#webpage"}})
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, separators=(",", ":"))

def minify_css(css):
    """Minifie le CSS (commentaires, espaces) pour l’intégrer dans chaque page."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>~])\s*", r"\1", css)   # « + » gardé : calc() exige ses espaces
    return css.replace(";}", "}").strip()

# CSS intégré dans le <head> : aucune requête bloquante avant le premier affichage
CSS = minify_css(open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8").read())

def head(slug, meta):
    robots = "noindex,follow" if meta.get("noindex") else "index,follow,max-image-preview:large,max-snippet:-1"
    u = url(slug)
    return f'''<!DOCTYPE html>
<html lang="fr-FR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(meta["title"])}</title>
<meta name="description" content="{esc(meta["desc"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{u}">
<style>{CSS}</style>
<script>document.documentElement.classList.add("js")</script>
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon-96.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#F6F1E7"><meta name="author" content="{AUTHOR}">
<meta property="og:type" content="{"website" if slug == "index" else "article"}"><meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(meta["title"])}"><meta property="og:description" content="{esc(meta["desc"])}"><meta property="og:url" content="{u}">
<meta property="og:image" content="{OG_IMAGE}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Assiette de colzotto des champs : blé crémeux, champignons et huile de colza">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(meta["title"])}"><meta name="twitter:description" content="{esc(meta["desc"])}"><meta name="twitter:image" content="{OG_IMAGE}">
<script type="application/ld+json">{graph(slug, meta)}</script>
</head>'''

def asset_version(name):
    """Empreinte du fichier : le cache du navigateur se renouvelle dès qu’il change."""
    import hashlib
    with open(os.path.join(ROOT, "assets", name), "rb") as f: return hashlib.sha1(f.read()).hexdigest()[:10]

SCRIPTS = f'<script src="/assets/consent.js?v={asset_version("consent.js")}" defer></script><script src="/assets/site.js?v={asset_version("site.js")}" defer></script>'

def render_tokens(src, slug, meta):
    def img(m):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        kw = {"eager": "eager" in m.group(1).split()}
        if "sizes" in a: kw["sizes"] = a["sizes"]
        return picture(a["name"], a["alt"], **kw)
    src = re.sub(r"\{\{img ([^}]*)\}\}", img, src)
    src = re.sub(r"\{\{icon ([\w-]+)(?: ([\w -]+))?\}\}", lambda m: icon(m.group(1), m.group(2) or "i"), src)
    src = re.sub(r"\{\{faq-pick ([^}]*)\}\}", lambda m: faq_pick([q.strip() for q in m.group(1).split("||")]), src)
    tokens = {"{{breadcrumb}}": breadcrumb(slug) if slug in PAGES and slug != "index" else "", "{{pager}}": pager(meta), "{{byline}}": byline(slug) if slug in PAGES else "",
              "{{ingredients}}": ingredients_html(), "{{steps}}": steps_html(), "{{faq}}": faq_html(),
              "{{quiz}}": quiz_html(), "{{servings}}": str(SERVINGS), "{{quiz-count}}": str(len(QUIZ)),
              "{{faq-count}}": str(sum(len(i) for _, i in FAQ))}
    for k, v in tokens.items(): src = src.replace(k, v)
    left = re.findall(r"\{\{[^}]*\}\}", src)
    if left: raise SystemExit(f"{slug} : balise inconnue {left[0]}")
    return src

@functools.lru_cache(maxsize=None)
def lastmod(slug):
    """Date de dernière modification réelle de la page (git), pour le sitemap."""
    import datetime, subprocess
    src = os.path.join("src", "pages", slug + ".html")
    try:
        git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        if git("status", "--porcelain", "--", src):
            return datetime.date.today().isoformat()
        return git("log", "-1", "--format=%cs", "--", src) or MODIFIED
    except (OSError, subprocess.CalledProcessError):
        return MODIFIED

def write(name, content):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f: f.write(content)

def build():
    for slug, meta in PAGES.items():
        body = open(os.path.join(ROOT, "src", "pages", slug + ".html"), encoding="utf-8").read()
        main = render_tokens(body, slug, meta)
        write(slug + ".html", head(slug, meta) + f'\n<body>\n{header(slug)}\n<main id="contenu">\n{main}\n</main>\n{footer()}\n{SCRIPTS}\n</body></html>\n')
    # Page 404
    e404 = render_tokens(open(os.path.join(ROOT, "src", "pages", "404.html"), encoding="utf-8").read(), "404", {})
    write("404.html", f'''<!DOCTYPE html>
<html lang="fr-FR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page introuvable | {SITE}</title><meta name="robots" content="noindex">
<style>{CSS}</style><script>document.documentElement.classList.add("js")</script>
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon-96.png" type="image/png" sizes="96x96"><meta name="theme-color" content="#F6F1E7"></head>
<body>{header("404")}<main id="contenu">{e404}</main>{footer()}{SCRIPTS}</body></html>
''')
    # Anciennes adresses : redirection vers la nouvelle page
    for old, new in REDIRECTS.items():
        write(old + ".html", f'''<!DOCTYPE html>
<html lang="fr-FR"><head><meta charset="utf-8"><title>Page déplacée | {SITE}</title>
<link rel="canonical" href="{url(new)}">
<meta http-equiv="refresh" content="0; url={path(new)}"><script>location.replace("{path(new)}")</script></head>
<body><p>Cette page a été déplacée : <a href="{path(new)}">{esc(PAGES[new]["label"])}</a>.</p></body></html>
''')
    # Sitemap
    images = {"index": "hero-colzotto-des-champs-1600", "recette": "colzotto-des-champs-16x9", "decouvrir": "colzotto-gros-plan-1600", "beauce": "champ-colza-fleurs-1600", **GUIDE_IMAGES}
    rows = []
    for slug, meta in PAGES.items():
        if meta.get("noindex"): continue
        img = f"<image:image><image:loc>{BASE}/assets/img/{images[slug]}.jpg</image:loc></image:image>" if slug in images else ""
        rows.append(f"<url><loc>{url(slug)}</loc><lastmod>{lastmod(slug)}</lastmod>{img}</url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(rows) + "\n</urlset>\n")
    print(f"Site généré : {len(PAGES)} pages, 404, {len(REDIRECTS)} redirections, sitemap.")

if __name__ == "__main__":
    build()
