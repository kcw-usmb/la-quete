#!/usr/bin/env python3
"""Construit les pages Quarto du livre à partir des exports Markdown des Google Docs.

Usage : python3 outils/construire.py

Entrées : _sources/NN.md (export « Markdown » de Google Docs, NN = numéro du chapitre,
48 = annexe C). Sorties : chapitres/<slug>/index.qmd, annexes/<slug>/index.qmd,
_quarto.yml (liste des chapitres) et index.qmd (accueil et sommaire).

Seuls les chapitres listés dans PUBLIES sont convertis. Un chapitre qui contient encore
une balise [À VÉRIFIER] ou [À COMPLÉTER] arrête la construction (contrôle bloquant).
"""
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCES = RACINE / "_sources"
SITE = "https://kcw-usmb.github.io/la-quete/"

TITRES = [
    "D'où vient la richesse ?", "Le marché est-il naturel ?", "Comment se partage la valeur ajoutée ?",
    "Peut-on mettre un prix sur tout ?", "Sommes-nous rationnels ?",
    "Pourquoi des individus rationnels produisent-ils ensemble des absurdités ?",
    "Que valent les chiffres de l'économie ?", "Pourquoi du chômage alors qu'il y a du travail à faire ?",
    "Qu'est-ce que la monnaie ?", "L'État peut-il créer de l'argent sans limite ?",
    "Pourquoi les prix s'envolent-ils ?", "Pourquoi les crises reviennent-elles toujours ?",
    "La dette publique est-elle une bombe ou un épouvantail ?", "Les inégalités sont-elles le prix de la croissance ?",
    "Pourquoi l'État-providence a-t-il triomphé après 1945 ?", "Pourquoi s'est-on retourné contre l'État après 1980 ?",
    "Jusqu'où peut aller le rejet de l'État ?", "D'où viennent les innovations ?",
    "Comment les entreprises changent-elles ?", "Pourquoi la technique suit-elle des rails ?",
    "Pourquoi l'économie avance-t-elle par grandes vagues ?", "Pourquoi pas de Silicon Valley en Europe ?",
    "Que va faire l'IA ?", "Pourquoi certains pays sont-ils riches et d'autres pauvres ?",
    "Pourquoi certains territoires décrochent-ils ?", "L'aide au développement sert-elle à quelque chose ?",
    "La Chine a-t-elle inventé une autre voie ?", "Que peut une union d'États qui n'est pas un État ?",
    "L'euro était-il une erreur ?", "Le commerce rend-il la paix plus probable ?",
    "L'Europe peut-elle tenir entre Washington et Pékin ?", "Pourquoi l'État fait-il ce que le marché ne fait pas ?",
    "Y a-t-il trop d'État ? Deux siècles de critique", "L'État dépense-t-il trop, ou mal ?",
    "Qui paiera nos retraites ?", "Taxer les riches les fait-il fuir ?",
    "Pourquoi la taxe carbone met-elle les gens dans la rue ?", "Où sont passés les États stratèges ?",
    "Comment savoir si une politique a marché ?", "Pourquoi les règles comptent-elles plus que les joueurs ?",
    "Le capitalisme a-t-il plusieurs visages ?", "Qui possède l'IA possède-t-il l'économie ?",
    "Le marché et la démocratie peuvent-ils vivre ensemble ?",
    "Le capitalisme peut-il respecter les limites planétaires ?",
    "Faut-il une seule science économique ?",
]

PARTIES = [
    ("Partie I", "Les questions fondatrices", 1, 6),
    ("Partie II", "Les grandes questions modernes", 7, 17),
    ("Partie III", "Innover", 18, 23),
    ("Partie IV", "Se développer", 24, 27),
    ("Partie V", "L'Europe", 28, 31),
    ("Partie VI", "L'action publique", 32, 39),
    ("Partie VII", "Les règles du jeu", 40, 44),
    ("Épilogue", "Pour finir", 45, 45),
]

# Adresses définitives (ne jamais renommer sans redirection).
PUBLIES = {
    1: "richesse",
    2: "marche",
    3: "valeur-ajoutee",
    4: "prix",
    6: "absurdites-collectives",
    7: "chiffres",
    8: "chomage",
    9: "monnaie",
    11: "inflation",
    14: "inegalites",
    16: "contre-l-etat",
    22: "silicon-valley",
    23: "ia",
}

ANNEXES = [
    ("A", "La boîte à outils", "Savoir lire un taux, un indice, un ratio de dette.", None),
    ("B", "Le lexique de la logique", "Les sophismes rencontrés au fil des chapitres, classés par familles.", None),
    ("C", "Le bestiaire des économistes", "Les personnages du livre, rangés par familles.", "bestiaire"),
]

ANCRES = [
    (r"^L'énigme", "enigme"),
    (r"^Ce que répondent les écoles", "ecoles"),
    (r"^Le piège logique", "piege"),
    (r"^Le cas d'actualité", "actualite"),
    (r"^Retour à l'énigme", "retour-enigme"),
    (r"^À vous de jouer", "a-vous-de-jouer"),
    (r"^Pour aller plus loin", "aller-plus-loin"),
]


def esc_yaml(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def lien_chapitre(n, depuis_annexe=False):
    slug = PUBLIES.get(n)
    if not slug:
        return None
    return f"{SITE}chapitres/{slug}/"


def renvois(texte):
    """« → chapitre 9 » devient un lien quand le chapitre 9 est en ligne."""
    def rep(m):
        n = int(m.group(1))
        url = lien_chapitre(n)
        return f"[→ chapitre {n}]({url})" if url else m.group(0)
    texte = re.sub(r"→ chapitre (\d+)(?!\d)", rep, texte)

    def rep_pl(m):
        nums = m.group(1)
        def r(mm):
            n = int(mm.group(0))
            url = lien_chapitre(n)
            return f"[{n}]({url})" if url else mm.group(0)
        return "→ chapitres " + re.sub(r"\d+", r, nums)
    return re.sub(r"→ chapitres ((?:\d+(?:, | et ))+\d+)", rep_pl, texte)


def nettoyer(texte):
    texte = texte.replace("\r\n", "\n")
    # Titres : enlever le gras de l'export Google.
    texte = re.sub(r"^(#+) \*\*(.+?)\*\*\s*$", r"\1 \2", texte, flags=re.M)
    # Fils rouges et vignettes en marge.
    texte = re.sub(r"\\\[Fil rouge : ([^\]\\]+?)\\\]",
                   lambda m: f"[Fil rouge : {m.group(1)}]{{.fil-rouge}}", texte)
    texte = re.sub(r"\\\[(Portrait pixel|Médaillon à initiales)\\\] ?", "", texte)
    # Espaces insécables de fin de ligne laissés par l'export.
    texte = re.sub(r"[  ]+\n", "\n", texte)
    # Typographie française : espace fine insécable avant : ; ? ! » et après «.
    texte = re.sub(r"[  ]([:;?!»])", " \\1", texte)
    texte = re.sub(r"«[  ]", "« ", texte)
    # Exercices : le gras s'arrête au titre de l'exercice, pas au premier verbe.
    texte = re.sub(r"\*\*(Exercice \d+ — [^*]*?\))\.?[ \u00a0]+([^*]+?)\*\*", r"**\1.** \2", texte)
    return texte


def structurer(texte):
    lignes = texte.split("\n")
    out = []
    dans_piege = False
    for l in lignes:
        m = re.match(r"^(#{2,3}) (.+)$", l)
        if m:
            niveau, titre = m.groups()
            if dans_piege and niveau == "##":
                out.append(":::\n")
                dans_piege = False
            for motif, ancre in ANCRES:
                if re.match(motif, titre):
                    titre = f"{titre} {{#{ancre}}}"
                    break
            l = f"{niveau} {titre}"
            if titre.startswith("Le piège logique"):
                out.append("::: {.piege}")
                out.append(l)
                dans_piege = True
                continue
        # Encadré portrait : paragraphe qui commence par « ***Portrait — ».
        if l.startswith("***Portrait"):
            out.append("::: {.portrait}")
            out.append(l)
            out.append(":::")
            continue
        out.append(l)
    if dans_piege:
        out.append(":::")
    return "\n".join(out)


def chapitre(n, slug):
    src = (SOURCES / f"{n:02d}.md").read_text(encoding="utf-8")
    if re.search(r"À VÉRIFIER|À COMPLÉTER", src):
        sys.exit(f"Chapitre {n} : balise [À VÉRIFIER] ou [À COMPLÉTER] présente, publication refusée.")
    texte = nettoyer(src)
    texte = re.sub(r"^# .+\n", "", texte, count=1)
    texte = structurer(renvois(texte))
    titre = TITRES[n - 1]
    entete = (
        "---\n"
        f"title: {esc_yaml(titre)}\n"
        f"subtitle: {esc_yaml(f'Chapitre {n}')}\n"
        f"description: {esc_yaml(f'La Quête — le livre, chapitre {n} : {titre}')}\n"
        "---\n\n"
    )
    dest = RACINE / "chapitres" / slug / "index.qmd"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(entete + texte.strip() + "\n", encoding="utf-8")
    return f"chapitres/{slug}/index.qmd"


def bestiaire():
    src = (SOURCES / "48.md").read_text(encoding="utf-8")
    if re.search(r"À VÉRIFIER|À COMPLÉTER", src):
        sys.exit("Annexe C : balise présente, publication refusée.")
    texte = nettoyer(src)
    texte = re.sub(r"^# .+\n", "", texte, count=1)
    # Renvois « chapitres 1 et 31 » dans les fiches : lien quand le chapitre est en ligne.
    def rep(m):
        mot, nums = m.group(1), m.group(2)
        def r(mm):
            n = int(mm.group(0))
            url = lien_chapitre(n)
            return f"[{n}]({url})" if url else mm.group(0)
        return mot + " " + re.sub(r"\d+", r, nums)
    texte = re.sub(r"(chapitres?) ((?:\d+(?:, | et ))*\d+)", rep, texte)
    entete = (
        "---\n"
        'title: "Le bestiaire des économistes"\n'
        'subtitle: "Annexe C"\n'
        "---\n\n"
    )
    dest = RACINE / "annexes" / "bestiaire" / "index.qmd"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(entete + texte.strip() + "\n", encoding="utf-8")
    return "annexes/bestiaire/index.qmd"


def sommaire_html():
    h = ['<section id="sommaire" class="sommaire">', '<h2>Sommaire</h2>',
         '<p class="legende"><span class="pastille en-ligne"></span> en ligne '
         '<span class="pastille relecture"></span> en relecture</p>']
    for num, nom, a, b in PARTIES:
        h.append('<div class="partie">')
        h.append(f'<p class="partie-num">{num}</p><h3>{nom}</h3><ol>')
        for n in range(a, b + 1):
            t = TITRES[n - 1].replace("'", "’")
            if n in PUBLIES:
                h.append(f'<li class="en-ligne"><span class="pastille en-ligne" aria-hidden="true"></span>'
                         f'<span class="num">{n}</span> <a href="chapitres/{PUBLIES[n]}/">{t}</a></li>')
            else:
                h.append(f'<li class="relecture"><span class="pastille relecture" aria-hidden="true"></span>'
                         f'<span class="num">{n}</span> {t} <span class="visually-hidden">(en relecture)</span></li>')
        h.append("</ol></div>")
    h.append('<div class="annexes"><h3>Annexes</h3><div class="cartes">')
    for lettre, nom, desc, slug in ANNEXES:
        tag = "en ligne" if slug else "en relecture"
        nom, desc = nom.replace("'", "’"), desc.replace("'", "’")
        corps = f'<p class="partie-num">Annexe {lettre} · {tag}</p><p class="carte-titre">{nom}</p><p>{desc}</p>'
        if slug:
            h.append(f'<a class="carte" href="annexes/{slug}/">{corps}</a>')
        else:
            h.append(f'<div class="carte relecture">{corps}</div>')
    h.append("</div></div></section>")
    return "\n".join(h)


def accueil():
    gabarit = (RACINE / "outils" / "accueil.gabarit.qmd").read_text(encoding="utf-8")
    (RACINE / "index.qmd").write_text(gabarit.replace("<!-- SOMMAIRE -->", sommaire_html()), encoding="utf-8")


def config(fichiers_chap, fichier_annexe):
    gabarit = (RACINE / "outils" / "_quarto.gabarit.yml").read_text(encoding="utf-8")
    blocs = []
    for num, nom, a, b in PARTIES:
        presents = [n for n in range(a, b + 1) if n in PUBLIES]
        if not presents:
            continue
        blocs.append(f"    - part: {esc_yaml(f'{num} — {nom}')}")
        blocs.append("      chapters:")
        for n in presents:
            blocs.append(f"        - {fichiers_chap[n]}")
    blocs.append('    - part: "Annexes"')
    blocs.append("      chapters:")
    blocs.append(f"        - {fichier_annexe}")
    (RACINE / "_quarto.yml").write_text(gabarit.replace("    # CHAPITRES", "\n".join(blocs)), encoding="utf-8")


def main():
    fichiers = {n: chapitre(n, s) for n, s in PUBLIES.items()}
    annexe = bestiaire()
    accueil()
    config(fichiers, annexe)
    print(f"{len(fichiers)} chapitres et 1 annexe construits.")


if __name__ == "__main__":
    main()
