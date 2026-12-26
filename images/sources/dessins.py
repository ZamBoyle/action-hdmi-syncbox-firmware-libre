#!/usr/bin/env python3
"""Dessine les images du guide, en SVG. Usage : python3 dessins.py DOSSIER [en], puis convertir chaque .html en .png.

Un mur au crépuscule, des dessins au trait comme une notice de montage, et la lumière du ruban pour seule couleur."""
import pathlib
import sys

MUR, OMBRE, TRAIT, DOUX = "#262d54", "#1a2042", "#f5f2ea", "#b3bae0"
CORAIL, AMBRE, MENTHE, AZUR, VIOLET, ROUGE = "#ff6f59", "#ffc247", "#43e0a3", "#4ea6ff", "#b184ff", "#ff3b3b"
POLICE = "Ubuntu, 'Segoe UI', sans-serif"
compteur = 0
anglais = False

ANGLAIS = {
    # chemin
    "Préparer": "Prepare", "les outils et": "the tools and", "ton Wi-Fi": "your Wi-Fi",
    "Ouvrir la porte": "Open the door", "par le Wi-Fi,": "over Wi-Fi,", "sans vis": "no screws",
    "Donner le Wi-Fi": "Give it Wi-Fi", "depuis ton": "from your", "téléphone": "phone",
    "Envoyer": "Send", "le firmware": "the final", "définitif": "firmware",
    "Régler": "Adjust", "la lumière": "the light", "à ton goût": "to your taste",
    "Rien n'est modifié": "Nothing changed yet",
    "À partir d'ici, l'appli d'origine ne marche plus": "From here on, the original app no longer works",
    "De l'étape 2 aux premières couleurs, il nous a fallu 22 minutes.": "From step 2 to the first colours, it took us 22 minutes.",
    # branchement
    "Télé": "TV", "Shield, console,": "Shield, console,", "lecteur, décodeur": "player, TV decoder", "Boîtier": "Box",
    "HDMI": "HDMI", "ruban": "strip", "12 V": "12 V", "Jamais d'USB sur le 12 V": "Never USB on the 12 V",
    # ruban_dit
    "Clignote vite": "Blinks fast", "Pas encore prêt :": "Not ready yet:", "coupe, rallume": "power it off", "3 fois": "and on, 3 times",
    "Clignote lentement": "Blinks slowly", "Prêt pour": "Ready for", "l'étape 2": "step 2",
    "Rouge, sans bouger": "Steady red", "Normal après": "Normal after", "Suit l'image": "Follows the picture", "C'est gagné": "You did it",
    # telephone
    "Wi-Fi": "Wi-Fi", "Ma maison": "My home", "kickstart-bk7238-": "kickstart-bk7238-", "tuya": "tuya", "Le voisin": "Next door",
    "Choisis ce réseau ouvert": "Pick this open network", "Page du boîtier": "The box's page", "Mot de passe": "Password",
    "Enregistrer": "Save", "Donne-lui ton Wi-Fi 2,4 GHz": "Give it your 2.4 GHz Wi-Fi",
    # blocs
    "12 blocs": "12 blocks", "8 blocs": "8 blocks", "Ta télé, vue de face": "Your TV, from the front",
    "1 bloc = 3 LED = 9,2 cm": "1 block = 3 LEDs = 9.2 cm", "28 blocs en tout": "28 blocks in all",
    "Le ruban commence ici": "The strip starts here", "et finit ici": "and ends here",
    "Longueur du ruban sur un côté, en cm ÷ 9,2 = nombre de blocs": "Length of strip on one side, in cm ÷ 9.2 = number of blocks",
    # supports
    "Télé 55 pouces, vue de derrière": "55-inch TV, from behind", "10 supports, à 3 cm du bord": "10 clips, 3 cm from the edge",
    "Coins arrondis, jamais pliés": "Rounded corners, never folded",
    "Distances en cm, mesurées sur la télé": "Distances in cm, measured on the TV", "Fin du ruban": "End of the strip",
    # verifier
    "6 LED de chaque côté": "6 LEDs on each side", "Bien réglé": "Correct", "9 LED de chaque côté": "9 LEDs on each side",
    "Ajoute 1 bloc par côté": "Add 1 block per side", "!": "!",
    "Compte les LED allumées sur un côté, pendant que la mire est à l'écran": "Count the lit LEDs on one side, with the test picture on screen",
    # secours
    "L'étape 2 ne part pas": "Step 2 won't start", "Le programme est intact.": "The program is intact.", "Tu recommences.": "Just try again.",
    "Le Wi-Fi est mauvais": "Wrong Wi-Fi details", "Le boîtier ouvre son": "The box opens its", "réseau de secours.": "fallback network.",
    "Plus aucune réponse": "No answer at all", "Il reste le câble série,": "Repair by serial cable,", "boîtier ouvert.": "with the box open.",
}


def numero():
    global compteur
    compteur += 1
    return compteur


def texte(x, y, mots, taille=32, couleur=TRAIT, graisse=400, ancre="middle", fixe=False):
    if anglais and not isinstance(mots, int):
        mots = ANGLAIS[mots]  # un mot oublié arrête le dessin
    police = "'Ubuntu Mono', monospace" if fixe else POLICE
    return (f'<text x="{x}" y="{y}" font-size="{taille}" fill="{couleur}" font-weight="{graisse}" text-anchor="{ancre}" '
            f'font-family="{police}">{mots}</text>')


def lignes(x, y, toutes, taille=32, pas=1.32, **k):
    return "".join(texte(x, y + n * taille * pas, l, taille, **k) for n, l in enumerate(toutes))


def trait(d, couleur=TRAIT, gros=5, plus=""):
    return f'<path d="{d}" fill="none" stroke="{couleur}" stroke-width="{gros}" stroke-linecap="round" stroke-linejoin="round" {plus}/>'


def cadre(x, y, w, h, r=14, fond="none", couleur=TRAIT, gros=5, plus=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fond}" stroke="{couleur}" stroke-width="{gros}" {plus}/>'


def flou(dedans, force, opacite=1.0):
    n = numero()
    return (f'<defs><filter id="f{n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{force}"/></filter></defs>'
            f'<g filter="url(#f{n})" opacity="{opacite}">{dedans}</g>')


def melange(a, b, t):
    p = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(u + (v - u) * t):02x}" for u, v in zip(p(a), p(b)))


def rampe(points, t):
    for (ta, a), (tb, b) in zip(points, points[1:]):
        if t <= tb:
            return melange(a, b, (t - ta) / (tb - ta))
    return points[-1][1]


# Les couleurs du paysage de la télé, le long de chaque bord.
GAUCHE = [(0, "#2f8f78"), (.35, "#3aa99a"), (.6, "#4ea6ff"), (1, "#5b7dff")]
HAUT = [(0, "#5b7dff"), (.3, "#7f7bff"), (.55, "#c57bff"), (.8, "#ff8a7a"), (1, "#ffb14e")]
DROITE = [(0, "#ffb14e"), (.4, "#ff8f56"), (.65, "#e0785e"), (1, "#3f9a72")]


def zones(x, y, w, h, g=8, t=12, d=8):
    """Les blocs du ruban vus de face : du bas à gauche, par le haut, jusqu'en bas à droite. (x, y, w, h, couleur)"""
    out = []
    for n in range(g):
        out.append((x, y + h - (n + 1) * h / g, 0, h / g, rampe(GAUCHE, (n + .5) / g), "g"))
    for n in range(t):
        out.append((x + n * w / t, y, w / t, 0, rampe(HAUT, (n + .5) / t), "h"))
    for n in range(d):
        out.append((x + w, y + n * h / d, 0, h / d, rampe(DROITE, (n + .5) / d), "d"))
    return out


def halo(x, y, w, h, large=70, force=34, opacite=.95, g=8, t=12, d=8):
    blocs = ""
    for bx, by, bw, bh, c, cote in zones(x, y, w, h, g, t, d):
        if cote == "h":
            blocs += f'<rect x="{bx - 2}" y="{by - large}" width="{bw + 4}" height="{large + 20}" fill="{c}"/>'
        else:
            blocs += f'<rect x="{bx - large if cote == "g" else bx - 20}" y="{by - 2}" width="{large + 20}" height="{bh + 4}" fill="{c}"/>'
    return flou(blocs, force * 1.7, opacite * .55) + flou(blocs, force * .7, opacite * .8)


def paysage(x, y, w, h):
    n = numero()
    s = lambda px, py: f"{x + px * w:.1f} {y + py * h:.1f}"
    return (f'<defs><clipPath id="p{n}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/></clipPath>'
            f'<linearGradient id="c{n}" x1="0" y1="0" x2="1" y2=".25"><stop offset="0" stop-color="#4b6df0"/><stop offset=".5" stop-color="#a877f0"/>'
            f'<stop offset=".8" stop-color="#ff8a7a"/><stop offset="1" stop-color="#ffb14e"/></linearGradient></defs><g clip-path="url(#p{n})">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#c{n})"/>'
            f'<circle cx="{x + .77 * w}" cy="{y + .47 * h}" r="{.13 * h}" fill="#fff0c4"/>'
            f'<path d="M {s(0, .62)} L {s(.2, .3)} L {s(.33, .5)} L {s(.45, .36)} L {s(.82, .9)} L {s(.82, 1)} L {s(0, 1)} Z" fill="#40478f"/>'
            f'<path d="M {s(.2, .3)} L {s(.26, .39)} L {s(.21, .42)} L {s(.165, .36)} Z" fill="{TRAIT}"/>'
            f'<path d="M {s(0, .78)} Q {s(.3, .6)} {s(.6, .8)} T {s(1.05, .72)} L {s(1, 1)} L {s(0, 1)} Z" fill="#2f8f78"/>'
            f'<path d="M {s(0, .92)} Q {s(.35, .78)} {s(.7, .95)} T {s(1.1, .88)} L {s(1, 1)} L {s(0, 1)} Z" fill="#1f6b5c"/></g>')


def tele(x, y, w, h, ecran=None, allume=True, repartition=(8, 12, 8)):
    b = max(8, w * .012)
    out = halo(x, y, w, h, large=w * .085, force=w * .045, g=repartition[0], t=repartition[1], d=repartition[2]) if allume else ""
    out += cadre(x, y, w, h, 12, "#0e1228")
    out += ecran if ecran is not None else paysage(x + b, y + b, w - 2 * b, h - 2 * b)
    return out


def boitier(x, y, w=230, h=62, voyant=MENTHE):
    return (cadre(x, y, w, h, 14, OMBRE) + f'<circle cx="{x + w - 28}" cy="{y + h / 2}" r="7" fill="{voyant}"/>'
            + trait(f"M {x + 24} {y + h / 2} h {w * .36}", DOUX, 4))


def coche(x, y, r=26, couleur=MENTHE):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{couleur}"/>'
            + trait(f"M {x - r * .42} {y + r * .04} l {r * .3} {r * .34} l {r * .56} {-r * .68}", OMBRE, r * .2))


def page(largeur, hauteur, dedans, fond=MUR):
    return (f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;background:transparent}}svg{{display:block}}</style>'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" height="{hauteur}" viewBox="0 0 {largeur} {hauteur}">'
            f'<defs><clipPath id="tout"><rect width="{largeur}" height="{hauteur}" rx="26"/></clipPath></defs>'
            f'<g clip-path="url(#tout)"><rect width="{largeur}" height="{hauteur}" fill="{fond}"/>{dedans}</g></svg>')


# ------------------------------------------------------------------ les images

def accueil():
    w, h = 1200, 640
    d = tele(300, 110, 600, 338)
    # Le meuble, le boîtier et ses câbles.
    d += f'<rect x="0" y="560" width="{w}" height="80" fill="{OMBRE}"/>' + trait("M 0 560 H 1200", gros=5)
    d += trait("M 520 448 L 500 484 H 700 L 680 448", gros=5)
    d += trait("M 590 484 V 498", gros=5) + boitier(485, 498)
    d += trait("M 715 540 C 790 540 770 560 860 545", gros=5) + cadre(860, 512, 150, 48, 8, OMBRE)
    d += f'<circle cx="884" cy="536" r="5" fill="{AZUR}"/>'
    # Une plante, un livre posé : on est dans un salon.
    d += trait("M 150 560 v -52 h 70 v 52") + trait("M 185 508 C 180 440 150 420 122 414 M 185 508 C 186 430 196 396 214 372 M 185 508 C 190 456 222 440 252 440", MENTHE)
    d += cadre(1066, 540, 92, 20, 4, OMBRE) + cadre(1076, 520, 76, 20, 4, OMBRE)
    return page(w, h, d)


def chemin():
    w, h = 1200, 560
    xs = [130, 365, 600, 835, 1070]
    y = 210
    d = trait(f"M 40 {y} H {w - 40}", OMBRE, 22)
    lum = [AZUR, VIOLET, CORAIL, AMBRE, MENTHE]
    n = numero()
    d += (f'<defs><linearGradient id="r{n}" gradientUnits="userSpaceOnUse" x1="{xs[0]}" y1="0" x2="{xs[4]}" y2="0">'
          + "".join(f'<stop offset="{i / 4}" stop-color="{c}"/>' for i, c in enumerate(lum)) + "</linearGradient></defs>")
    d += flou(f'<rect x="{xs[0]}" y="{y - 14}" width="{xs[4] - xs[0]}" height="28" fill="url(#r{n})"/>', 16, .8)
    d += f'<rect x="{xs[0]}" y="{y - 5}" width="{xs[4] - xs[0]}" height="10" fill="url(#r{n})"/>'
    noms = [("Préparer", ["les outils et", "ton Wi-Fi"]), ("Ouvrir la porte", ["par le Wi-Fi,", "sans vis"]),
            ("Donner le Wi-Fi", ["depuis ton", "téléphone"]), ("Envoyer", ["le firmware", "définitif"]), ("Régler", ["la lumière", "à ton goût"])]
    for i, (x, (nom, quoi)) in enumerate(zip(xs, noms)):
        d += f'<circle cx="{x}" cy="{y}" r="44" fill="{MUR}" stroke="{lum[i]}" stroke-width="7"/>' + texte(x, y + 15, i + 1, 44, graisse=700)
        d += texte(x, y + 102, nom, 28, graisse=700) + lignes(x, y + 144, quoi, 28, couleur=DOUX)
    # Avant l'étape 2, rien n'est changé.
    d += texte(44, 72, "Rien n'est modifié", 28, couleur=AZUR, graisse=700, ancre="start") + trait(f"M {xs[0]} 92 V 150", AZUR, 4, 'stroke-dasharray="2 12"')
    d += texte(xs[1] - 6, 72, "À partir d'ici, l'appli d'origine ne marche plus", 28, couleur=CORAIL, graisse=700, ancre="start") + trait(f"M {xs[1]} 92 V 150", CORAIL, 4, 'stroke-dasharray="2 12"')
    d += cadre(150, 446, 900, 78, 39, OMBRE, OMBRE)
    d += texte(600, 496, "De l'étape 2 aux premières couleurs, il nous a fallu 22 minutes.", 31, graisse=500)
    return page(w, h, d)


def branchement():
    w, h = 1200, 600
    d = tele(690, 60, 440, 250)
    d += texte(910, 370, "Télé", 32, graisse=700)
    d += cadre(60, 402, 250, 74, 12, OMBRE) + f'<circle cx="90" cy="439" r="7" fill="{AZUR}"/>'
    d += lignes(185, 520, ["Shield, console,", "lecteur, décodeur"], 29, couleur=DOUX)
    d += boitier(450, 396, 280, 86) + texte(590, 524, "Boîtier", 32, graisse=700)
    d += trait("M 310 439 H 450", AZUR, 8) + texte(380, 418, "HDMI", 27, couleur=AZUR, graisse=700)
    d += trait("M 640 396 C 640 300 600 190 690 190", VIOLET, 8) + texte(600, 262, "HDMI", 27, couleur=VIOLET, graisse=700, ancre="end")
    # Vu de face, le ruban part du bas à gauche : c'est là que son câble arrive.
    d += trait("M 690 396 C 690 350 690 340 690 312", AMBRE, 8) + texte(712, 352, "ruban", 27, couleur=AMBRE, graisse=700, ancre="start")
    d += trait("M 730 440 H 850", TRAIT, 6) + cadre(850, 412, 110, 56, 10, OMBRE) + texte(905, 450, "12 V", 28, graisse=700)
    d += cadre(796, 500, 360, 76, 14, OMBRE, CORAIL, 4) + texte(976, 548, "Jamais d'USB sur le 12 V", 29, couleur=CORAIL, graisse=700)
    return page(w, h, d)


def ruban_dit():
    w, h = 1200, 470
    d = ""
    etats = [("Clignote vite", ["Pas encore prêt :", "coupe, rallume", "3 fois"], "vite", None),
             ("Clignote lentement", ["Prêt pour", "l'étape 2"], "lent", "ok"),
             ("Rouge, sans bouger", ["Normal après", "l'étape 2"], "fixe", "ok"),
             ("Suit l'image", ["C'est gagné"], "image", "ok")]
    for i, (nom, quoi, genre, ok) in enumerate(etats):
        cx = 150 + i * 300
        x, y, lw, lh = cx - 88, 74, 176, 100
        if genre == "image":
            d += tele(x, y, lw, lh)
        else:
            tour = trait(f"M {x} {y + lh} V {y} H {x + lw} V {y + lh}", ROUGE, 22)
            d += flou(tour, 20, .95 if genre == "fixe" else .7) + trait(f"M {x} {y + lh} V {y} H {x + lw} V {y + lh}", ROUGE, 7)
            d += cadre(x, y, lw, lh, 8, "#0e1228")
            if genre != "fixe":
                pas, larg = (22, 11) if genre == "vite" else (56, 28)
                m = "".join(f"M {cx - 78 + k * pas} 236 v -20 h {larg} v 20" + (f" h {pas - larg} " if (k + 1) * pas < 150 else " ") for k in range(int(156 // pas)))
                d += trait(m, ROUGE, 4)
            else:
                d += trait(f"M {cx - 78} 216 H {cx + 78}", ROUGE, 4)
        d += texte(cx, 292, nom, 30, graisse=700) + lignes(cx, 334, quoi, 28, couleur=DOUX)
        if ok:
            d += coche(cx, 432 if len(quoi) < 3 else 446, 20)
        if i:
            d += trait(f"M {i * 300} 60 V 430", OMBRE, 4)
    return page(w, h, d)


def telephone():
    w, h = 1200, 740

    def appareil(x):
        return cadre(x, 40, 330, 600, 40, "#0e1228", gros=6) + f'<rect x="{x + 120}" y="58" width="90" height="12" rx="6" fill="{OMBRE}"/>'

    def onde(x, y, c):
        return "".join(trait(f"M {x - r} {y - r * .55} Q {x} {y - r * 1.35} {x + r} {y - r * .55}", c, 4) for r in (7, 14, 21)) + f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"/>'
    d = appareil(110) + texte(275, 128, "Wi-Fi", 34, graisse=700)
    for i, (nom, fort) in enumerate([("Ma maison", False), ("kickstart-bk7238-", True), ("Le voisin", False)]):
        y = 168 + i * 116
        if fort:
            d += flou(cadre(130, y, 290, 100, 18, AMBRE, AMBRE), 16, .55) + cadre(130, y, 290, 100, 18, AMBRE, AMBRE)
            d += texte(196, y + 46, nom, 26, couleur=OMBRE, graisse=700, ancre="start") + texte(196, y + 78, "tuya", 26, couleur=OMBRE, graisse=700, ancre="start")
            d += onde(158, y + 64, OMBRE)
        else:
            d += cadre(130, y + 8, 290, 84, 18, OMBRE, OMBRE) + texte(196, y + 60, nom, 28, couleur=DOUX, ancre="start") + onde(158, y + 64, DOUX)
    d += texte(275, 692, "Choisis ce réseau ouvert", 31, graisse=700)
    d += trait("M 500 330 H 690 M 660 300 L 692 330 L 660 360", MENTHE, 8)
    d += appareil(760) + lignes(925, 130, ["Page du boîtier"], 32, graisse=700)
    for i, nom in enumerate(["Ma maison", "Le voisin"]):
        y = 164 + i * 88
        d += cadre(780, y, 290, 74, 16, OMBRE, AMBRE if i == 0 else OMBRE, 4) + texte(846, y + 47, nom, 28, couleur=TRAIT if i == 0 else DOUX, ancre="start") + onde(808, y + 50, AMBRE if i == 0 else DOUX)
    d += texte(790, 382, "Mot de passe", 26, couleur=DOUX, ancre="start") + cadre(780, 398, 290, 70, 14, OMBRE, DOUX, 3)
    d += "".join(f'<circle cx="{812 + k * 24}" cy="433" r="6" fill="{TRAIT}"/>' for k in range(8))
    d += cadre(780, 500, 290, 76, 38, MENTHE, MENTHE) + texte(925, 549, "Enregistrer", 30, couleur=OMBRE, graisse=700)
    d += texte(925, 692, "Donne-lui ton Wi-Fi 2,4 GHz", 31, graisse=700)
    return page(w, h, d)


def blocs():
    w, h = 1200, 800
    x, y, lw, lh = 260, 130, 680, 390
    d = halo(x, y, lw, lh, 70, 34, .8) + cadre(x, y, lw, lh, 12, "#0e1228")
    # Le ruban, bloc par bloc, et le numéro d'ordre des blocs de chaque côté.
    for bx, by, bw, bh, c, cote in zones(x, y, lw, lh):
        if cote == "h":
            d += f'<rect x="{bx + 3}" y="{by - 34}" width="{bw - 6}" height="24" rx="6" fill="{c}"/>'
        else:
            d += f'<rect x="{bx - 34 if cote == "g" else bx + 10}" y="{by + 3}" width="24" height="{bh - 6}" rx="6" fill="{c}"/>'
    d += texte(600, 74, "12 blocs", 38, graisse=700) + texte(122, 318, "8 blocs", 38, graisse=700) + texte(1078, 318, "8 blocs", 38, graisse=700)
    d += texte(600, 264, "Ta télé, vue de face", 36, graisse=700)
    d += lignes(600, 326, ["1 bloc = 3 LED = 9,2 cm", "28 blocs en tout"], 32, couleur=DOUX)
    d += trait("M 238 590 V 548 M 222 566 L 238 546 L 254 566", AMBRE, 6) + texte(238, 632, "Le ruban commence ici", 30, couleur=AMBRE, graisse=700)
    d += texte(962, 632, "et finit ici", 30, couleur=AMBRE, graisse=700) + trait("M 962 548 V 590 M 946 572 L 962 592 L 978 572", AMBRE, 6)
    d += cadre(120, 682, 960, 82, 41, OMBRE, OMBRE) + texte(600, 734, "Longueur du ruban sur un côté, en cm ÷ 9,2 = nombre de blocs", 30, graisse=500)
    return page(w, h, d)


def supports():
    w, h = 1200, 860
    x, y, lw, lh = 220, 190, 760, 436
    e = lw / 122
    r = 3 * e
    d = cadre(x, y, lw, lh, 12, "#0e1228")
    ruban = f"M {x + lw - r} {y + lh} V {y + 9 * e} Q {x + lw - r} {y + r} {x + lw - 9 * e} {y + r} H {x + 9 * e} Q {x + r} {y + r} {x + r} {y + 9 * e} V {y + lh}"
    d += flou(trait(ruban, AMBRE, 20), 12, .6) + trait(ruban, AMBRE, 10)
    p = lambda px, py: f'<circle cx="{px}" cy="{py}" r="15" fill="{TRAIT}" stroke="{MUR}" stroke-width="5"/>'
    for cm in (10, 35, 61, 87, 112):
        d += trait(f"M {x + cm * e} {y - 16} V {y - 44}", DOUX, 3) + p(x + cm * e, y + r) + texte(x + cm * e, y - 60, cm, 38, graisse=700)
    for cm in (12, 60):
        d += p(x + r, y + cm * e) + texte(x - 26, y + cm * e + 13, cm, 38, graisse=700, ancre="end")
    for cm in (12, 36, 60):
        d += p(x + lw - r, y + cm * e) + texte(x + lw + 26, y + cm * e + 13, cm, 38, graisse=700, ancre="start")
    d += texte(600, 62, "Télé 55 pouces, vue de derrière", 38, graisse=700)
    d += lignes(600, 366, ["10 supports, à 3 cm du bord", "Coins arrondis, jamais pliés"], 34, couleur=TRAIT, graisse=500) + texte(600, 470, "Distances en cm, mesurées sur la télé", 29, couleur=DOUX)
    d += trait(f"M {x + lw - r} {y + lh + 14} V 700", AMBRE, 6, 'stroke-dasharray="2 14"') + boitier(x + lw - r - 130, 706, 260, 76)
    d += texte(x + lw - r, 826, "Boîtier", 32, graisse=700) + texte(x + r, y + lh + 58, "Fin du ruban", 30, couleur=DOUX)
    return page(w, h, d)


def verifier():
    w, h = 1200, 600
    d = ""
    for i, (led, titre, quoi, bon) in enumerate([(6, "6 LED de chaque côté", "Bien réglé", True), (9, "9 LED de chaque côté", "Ajoute 1 bloc par côté", False)]):
        x, y, lw, lh = 110 + i * 560, 90, 420, 240
        c = 42
        # La mire : noir, un carré blanc dans chaque coin du haut, du gris en bas.
        ecran = (f'<rect x="{x + 8}" y="{y + 8}" width="{lw - 16}" height="{lh - 16}" fill="#000"/><rect x="{x + 8}" y="{y + 8}" width="{c + 8}" height="{c}" fill="#fff"/>'
                 f'<rect x="{x + lw - 16 - c}" y="{y + 8}" width="{c + 8}" height="{c}" fill="#fff"/><rect x="{x + lw / 2 - 60}" y="{y + lh - 40}" width="120" height="32" fill="#777"/>')
        pas = 11
        leds = "".join(f'<circle cx="{px}" cy="{y + 6 + k * pas}" r="4.6" fill="{TRAIT}" opacity="{1 if k < led - 3 else .5}"/>' for k in range(led) for px in (x - 20, x + lw + 20))
        # Calculé avec le code des zones : bien réglé, 3 LED vives puis 3 plus faibles ; un bloc de trop en haut, 3 faibles.
        haut = "".join(f'<circle cx="{x + 8 + k * pas if s else x + lw - 8 - k * pas}" cy="{y - 20}" r="4.6" fill="{TRAIT}" opacity="{1 if bon and k < 3 else .5}"/>' for k in range(6 if bon else 3) for s in (0, 1))
        d += flou(leds + haut, 13, 1) + flou(leds, 5, 1) + cadre(x, y, lw, lh, 12, "#0e1228") + ecran + leds + haut
        d += texte(x + lw / 2, 412, titre, 38, graisse=700) + texte(x + lw / 2 + 22, 470, quoi, 34, couleur=MENTHE if bon else AMBRE, graisse=500)
        lx = x + lw / 2 + 22 - (100 if bon else 200)
        d += coche(lx - 22, 458, 22) if bon else f'<circle cx="{lx - 14}" cy="458" r="22" fill="{AMBRE}"/>' + texte(lx - 14, 470, "!", 34, couleur=OMBRE, graisse=700)
    d += trait("M 600 60 V 500", OMBRE, 4)
    d += texte(600, 562, "Compte les LED allumées sur un côté, pendant que la mire est à l'écran", 30, couleur=DOUX)
    return page(w, h, d)


def secours():
    w, h = 1200, 410
    d = ""
    for i, (nom, quoi, c) in enumerate([("L'étape 2 ne part pas", ["Le programme est intact.", "Tu recommences."], MENTHE),
                                        ("Le Wi-Fi est mauvais", ["Le boîtier ouvre son", "réseau de secours."], AMBRE),
                                        ("Plus aucune réponse", ["Il reste le câble série,", "boîtier ouvert."], CORAIL)]):
        cx = 210 + i * 390
        d += flou(f'<circle cx="{cx}" cy="140" r="58" fill="{c}"/>', 26, .6) + f'<circle cx="{cx}" cy="140" r="58" fill="{OMBRE}" stroke="{c}" stroke-width="7"/>'
        if i == 0:
            d += trait(f"M {cx - 24} 128 A 27 27 0 1 1 {cx - 20} 158 M {cx - 28} 104 L {cx - 25} 130 L {cx + 1} 126", c, 7)
        elif i == 1:
            d += "".join(trait(f"M {cx - r} {162 - r * .55} Q {cx} {162 - r * 1.4} {cx + r} {162 - r * .55}", c, 7) for r in (14, 28, 42)) + f'<circle cx="{cx}" cy="164" r="6" fill="{c}"/>'
        else:
            d += trait(f"M {cx - 40} 140 H {cx - 14} M {cx + 18} 128 H {cx + 40} M {cx + 18} 152 H {cx + 40}", c, 7) + cadre(cx - 14, 114, 32, 52, 8, "none", c, 7)
        d += texte(cx, 270, nom, 33, graisse=700) + lignes(cx, 322, quoi, 30, couleur=DOUX)
    return page(w, h, d)


IMAGES = {"accueil": accueil, "chemin": chemin, "branchement": branchement, "ruban-dit": ruban_dit, "telephone": telephone,
          "blocs": blocs, "supports": supports, "verifier": verifier, "secours": secours}

if __name__ == "__main__":
    dossier = pathlib.Path(sys.argv[1])
    dossier.mkdir(parents=True, exist_ok=True)
    anglais = sys.argv[2:] == ["en"]
    for nom, dessine in IMAGES.items():
        html = dessine()
        (dossier / f"{nom}.html").write_text(html, encoding="utf-8")
        taille = html.split('viewBox="0 0 ', 1)[1].split('"', 1)[0]
        print(nom, taille)
