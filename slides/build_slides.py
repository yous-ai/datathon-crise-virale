"""Construit le deck de restitution (12 slides, francais, 16:9) pour la cellule
communication du CNC.

Toutes les valeurs chiffrees citees dans ce script proviennent de
outputs/findings/*.md (aucune valeur inventee). Les images embarquees sont
celles deja produites dans outputs/figures/ (aucun graphique regenere ici).

Usage:
    python slides/build_slides.py
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "outputs" / "figures"
OUT_PATH = ROOT / "slides" / "datathon_crise_virale.pptx"

# 16:9 dimensions (widescreen)
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# Palette neutre
COLOR_DARK = RGBColor(0x1F, 0x2A, 0x37)
COLOR_ACCENT = RGBColor(0x2E, 0x5E, 0x8C)
COLOR_TEXT = RGBColor(0x33, 0x33, 0x33)
COLOR_LIGHT_BG = RGBColor(0xF4, 0xF6, 0xF8)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FIGS_USED: list[str] = []


def check_fig(name: str) -> Path:
    """Verifie qu'une figure existe avant de l'embarquer ; echoue bruyamment sinon."""
    p = FIG_DIR / name
    if not p.exists():
        raise FileNotFoundError(
            f"Figure manquante : {p}. Verifier outputs/figures/ avant de continuer."
        )
    FIGS_USED.append(name)
    return p


def add_blank_slide(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])  # layout blank


def set_background(slide, color: RGBColor):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = color


def add_title(slide, text: str, subtitle: str | None = None, dark: bool = False):
    color = COLOR_WHITE if dark else COLOR_DARK
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(1.1))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(30)
    p.font.bold = True
    p.font.color.rgb = color
    if subtitle:
        box2 = slide.shapes.add_textbox(Inches(0.6), Inches(1.05), Inches(12.1), Inches(0.6))
        tf2 = box2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = subtitle
        p2.font.size = Pt(16)
        p2.font.italic = True
        p2.font.color.rgb = COLOR_ACCENT if not dark else RGBColor(0xC9, 0xD6, 0xE3)
    # ligne d'accent
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.62), Inches(3.0), Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_ACCENT
    line.line.fill.background()


def add_bullets(slide, bullets: list[str], left=Inches(0.6), top=Inches(1.9),
                 width=Inches(12.1), height=Inches(5.0), font_size=16):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = COLOR_TEXT
        p.space_after = Pt(10)
    return box


def add_picture_fit(slide, img_path: Path, left, top, max_w, max_h):
    """Insere une image en respectant son ratio dans une boite max_w x max_h."""
    from PIL import Image

    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = Emu(int(max_w / ratio))
    else:
        h = max_h
        w = Emu(int(max_h * ratio))
    x = Emu(int(left + (max_w - w) / 2))
    y = Emu(int(top + (max_h - h) / 2))
    slide.shapes.add_picture(str(img_path), x, y, width=w, height=h)


def footer(slide, text: str):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(7.15), Inches(12.1), Inches(0.3))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(9)
    p.font.color.rgb = RGBColor(0x88, 0x88, 0x88)


def build() -> Presentation:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    # ---------- Slide 1 : Titre ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_DARK)
    box = s.shapes.add_textbox(Inches(0.9), Inches(2.5), Inches(11.5), Inches(2.0))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Anatomie d'une crise virale — Ultia × CNC"
    p.font.size = Pt(38)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE
    p.alignment = PP_ALIGN.LEFT
    box2 = s.shapes.add_textbox(Inches(0.9), Inches(4.1), Inches(11.5), Inches(0.8))
    tf2 = box2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = "Mandat cellule communication du CNC"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(0xC9, 0xD6, 0xE3)
    box3 = s.shapes.add_textbox(Inches(0.9), Inches(6.3), Inches(11.5), Inches(0.6))
    tf3 = box3.text_frame
    p3 = tf3.paragraphs[0]
    p3.text = "Equipe — [a completer]"
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(0x9A, 0xA5, 0xB0)
    line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(3.95), Inches(3.0), Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_ACCENT
    line.line.fill.background()

    # ---------- Slide 2 : Mission & methode ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Mission & methode")
    add_bullets(s, [
        "Mandat : produire, pour la cellule communication du CNC, une lecture factuelle de la crise Ultia — comment elle s'est propagee, qui l'a portee, quels registres de discours dominent.",
        "Grille de lecture en trois niveaux : le fait (ce qui s'est objectivement passe), le narratif (comment le fait est raconte et par qui), la dynamique (comment volume, ton et acteurs evoluent dans le temps).",
        "Corpus : 35 396 posts X/Twitter, 19 mars - 1er mai 2026, 10 437 auteurs uniques, 100 % en francais (source : synthese.md).",
        "Ce n'est pas du fake news, c'est une dynamique : le corpus ne contient pas de detection de fausses informations — l'analyse porte sur l'amplification, les acteurs et les registres de discours, pas sur la verite des contenus.",
        "Cinq axes d'analyse : Propagation, Acteurs, Narratifs, Coordination, Semantique (outputs/findings/).",
    ], font_size=17)
    footer(s, "Source : outputs/findings/synthese.md")

    # ---------- Slide 3 : Timeline ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Timeline de la crise")
    fig = check_fig("prop_timeline_daily.png")
    add_picture_fit(s, fig, Inches(0.6), Inches(1.85), Inches(7.6), Inches(4.7))
    add_bullets(s, [
        "Baseline (19-25 mars) : bruit institutionnel habituel, ~27 posts/j en moyenne.",
        "Etincelle (26 mars) : citations d'un live Twitch d'Ultia, puis communique du CNC a 14h08.",
        "Pic (27 mars) : 7 303 posts en une journee — l'amplification depasse la reaction a chaud.",
        "Decrue (28 mars - 2 avril) : chute rapide, demi-vie de 3 jours (retour sous 50 % du pic des le 30 mars).",
        "2e vague (8-10 avril) : ~2 504 posts, declenchee par la suspension du fonds.",
    ], left=Inches(8.35), width=Inches(4.4), font_size=13)
    footer(s, "Source : outputs/findings/propagation.md — figure : prop_timeline_daily.png")

    # ---------- Slide 4 : Propagation ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Propagation : patient zero & vitesse")
    fig = check_fig("prop_cumulative.png")
    add_picture_fit(s, fig, Inches(0.6), Inches(1.85), Inches(7.6), Inches(4.7))
    add_bullets(s, [
        "Pic du 27 mars : 7 303 posts, soit environ ×270 le volume habituel (baseline ~27 posts/j).",
        "Demi-vie de la crise : 3 jours (retour sous 50 % du pic des le 30 mars).",
        "86 % du volume total est du retweet (30 368/35 396) — la crise se propage par amplification, pas par creation de contenu (2 % seulement de posts ORIGINAL).",
        "Patient zero : le compte TwitchGauchiste publie le 26 mars un montage de citations du live Twitch d'Ultia ; le communique officiel du CNC (LeCNC, 14h08) suit et devient le post le plus retweete du jour (1 735 RT).",
    ], left=Inches(8.35), width=Inches(4.4), font_size=13)
    footer(s, "Source : outputs/findings/propagation.md — figure : prop_cumulative.png")

    # ---------- Slide 5 : Acteurs ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Acteurs : trois roles distincts")
    fig1 = check_fig("act_part_de_voix.png")
    fig2 = check_fig("act_top20_posts.png")
    add_picture_fit(s, fig1, Inches(0.5), Inches(1.85), Inches(6.0), Inches(4.6))
    add_picture_fit(s, fig2, Inches(6.7), Inches(1.85), Inches(6.0), Inches(4.6))
    add_bullets(s, [
        "Trois populations qui se recoupent peu : les spammeurs (longue traine, tres actifs, faible audience), les megaphones (peu de posts, tres retweetes), les sources (forte audience propre, ex. TwitchGauchiste, LeCNC).",
        "34 comptes ont un score de suspicion >= 3/4 (sur 138 comptes eligibles, >= 30 posts).",
        "Categorie institutionnel = quasi absente : 1 seul compte classe institutionnel sur 45 comptes majeurs identifies (LeCNC lui-meme), pour 0,2 % du volume total.",
    ], top=Inches(6.6), width=Inches(12.3), height=Inches(0.9), font_size=12)
    footer(s, "Source : outputs/findings/acteurs.md — figures : act_part_de_voix.png, act_top20_posts.png")

    # ---------- Slide 6 : Narratifs ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Narratifs : six registres qui se superposent")
    fig = check_fig("narr_trajectoires.png")
    add_picture_fit(s, fig, Inches(0.6), Inches(1.85), Inches(7.6), Inches(4.7))
    add_bullets(s, [
        "Etincelle (26 mars) : censure_discrimination (25,8 %) et copinage_favoritisme (23,7 %) emergent simultanement.",
        "Pic (27 mars) : copinage_favoritisme prend l'ascendant (24,7 % vs 14,1 %).",
        "Decrue : argent_public domine (71,5 % du volume de la phase).",
        "2e vague (8-10 avril) : suspension_fonds (22,2 %) et censure_discrimination (20,8 %) dominent, defense_ultia_harcelement atteint son maximum (16,5 %).",
        "Seulement ~32 posts sur tout le corpus (0,1 %) defendent explicitement le CNC comme institution.",
    ], left=Inches(8.35), width=Inches(4.4), font_size=13)
    footer(s, "Source : outputs/findings/narratifs.md — figure : narr_trajectoires.png")

    # ---------- Slide 7 : Coordination ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Coordination : verdict nuance")
    fig = check_fig("coord_bursts.png")
    add_picture_fit(s, fig, Inches(0.6), Inches(1.85), Inches(7.6), Inches(4.7))
    add_bullets(s, [
        "Aucun texte non-retweet n'est poste a l'identique par plus d'un auteur distinct dans ce corpus : duplicate_texts renvoie 0 groupe au seuil par defaut (>= 2 auteurs), burst_detection renvoie 0 burst.",
        "La propagation observee est compatible avec une amplification organique dominee par le retweet, pas avec une campagne de copier-coller orchestre.",
        "Limite methodologique : cette detection ne mesure que la duplication exacte de texte et la synchronisation dans une fenetre de 10 minutes — elle ne peut pas detecter une reformulation coordonnee.",
        "Formulation prudente : l'absence de duplication de texte ne permet pas d'exclure toute forme de coordination (consigne informelle de sujet) ; on ne peut affirmer ni bots, ni coordination organisee a partir de ces seuls indicateurs.",
    ], left=Inches(8.35), width=Inches(4.4), font_size=13)
    footer(s, "Source : outputs/findings/coordination.md — figure : coord_bursts.png")

    # ---------- Slide 8 : Semantique ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Semantique : ton et agressivite")
    fig1 = check_fig("sem_sentiment_timeline.png")
    fig2 = check_fig("sem_agressivite.png")
    add_picture_fit(s, fig1, Inches(0.5), Inches(1.85), Inches(6.0), Inches(4.6))
    add_picture_fit(s, fig2, Inches(6.7), Inches(1.85), Inches(6.0), Inches(4.6))
    add_bullets(s, [
        "Sentiment negatif : 28,1 % le 26 mars, 34,3 % le 27 mars (jour du pic de volume).",
        "Pic d'agressivite : 8,9 % le 27 mars, avec des pics locaux a 18,8 % le 29 mars et 19,0 % le 8 avril.",
        "Le narratif defense_ultia_harcelement concentre la plus forte part de sentiment negatif (52,0 %) parmi tous les narratifs — a mettre en regard, de maniere neutre, avec la justification du communique du 8 avril evoquant un climat degrade et des menaces.",
    ], top=Inches(6.6), width=Inches(12.3), height=Inches(0.9), font_size=12)
    footer(s, "Source : outputs/findings/semantique.md — figures : sem_sentiment_timeline.png, sem_agressivite.png")

    # ---------- Slide 9 : Lecture pour le CNC ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Lecture pour le CNC")
    add_bullets(s, [
        "Les donnees montrent que le pic d'amplification (27 mars, ×1,1 par rapport au 26 mars) survient le lendemain du communique officiel, et non le jour meme : le communique confirme et amplifie la polemique plutot qu'il ne la declenche seul.",
        "Les donnees montrent une demi-vie de crise de 3 jours (retour sous 50 % du pic des le 30 mars) : viser la fenetre de decrue pour communiquer, plutot que le pic, est coherent avec cette dynamique.",
        "Les donnees montrent qu'une decision institutionnelle ulterieure et distincte (suspension du fonds, 8 avril) relance mecaniquement le volume et la negativite (2e vague, ~2 504 posts), avec une signature narrative propre (suspension_fonds, regain du harcelement).",
        "Les donnees montrent que le narratif copinage_favoritisme prend l'ascendant sur censure_discrimination entre l'etincelle et le pic, avant qu'argent_public ne domine la decrue : les registres de contestation evoluent dans le temps.",
        "Les donnees montrent que la diffusion s'appuie sur un nombre restreint de comptes a forte portee (megaphones, sources), distincts des comptes les plus actifs en volume — ce sont eux qui structurent le narratif dominant.",
    ], font_size=15)
    footer(s, "Source : outputs/findings/synthese.md")

    # ---------- Slide 10 : Agent - architecture ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "L'agent — architecture")
    # 4 briques as pptx shapes
    briques = [
        ("Modele", "LLM (via LangChain)\nrepond en francais aux\nquestions de l'operateur"),
        ("Outils", "10 fonctions pandas\n(src/agent.py) : volume,\ncomptes, narratifs,\nsentiment, agressivite,\ncoordination..."),
        ("Instructions", "SYSTEM_PROMPT :\nanalyste de crise pour\nla cellule communication\ndu CNC, regle stricte\nd'usage des outils"),
        ("Memoire", "Corpus (load_corpus)\n35 396 posts, 19 mars -\n1er mai 2026"),
    ]
    x0 = Inches(0.6)
    w = Inches(2.9)
    gap = Inches(0.25)
    top = Inches(2.1)
    h = Inches(2.6)
    for i, (title, desc) in enumerate(briques):
        x = Emu(int(x0 + i * (w + gap)))
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, top, w, h)
        box.fill.solid()
        box.fill.fore_color.rgb = COLOR_ACCENT if i != 2 else COLOR_DARK
        box.line.fill.background()
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE
        p.alignment = PP_ALIGN.CENTER
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = RGBColor(0xE8, 0xEE, 0xF3)
        p2.alignment = PP_ALIGN.CENTER
    # arrows between boxes
    for i in range(3):
        x = Emu(int(x0 + (i + 1) * (w + gap) - gap))
        arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x, Emu(int(top + h / 2 - Pt(10))), gap, Pt(20))
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = COLOR_DARK
        arrow.line.fill.background()
    add_bullets(s, [
        "Regle anti-hallucination : tout chiffre cite dans un brief provient exclusivement d'un appel a l'un des outils ci-dessus — aucune valeur n'est generee ou estimee par l'agent lui-meme.",
        "Cible : la cellule communication de crise du CNC, via une question posee en francais (ex. « ou en est-on du narratif copinage ? »).",
    ], top=Inches(5.1), width=Inches(12.1), height=Inches(1.6), font_size=14)
    footer(s, "Source : outputs/findings/fiche_agent.md, src/agent.py")

    # ---------- Slide 11 : Agent - demo, scalabilite, roadmap ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Agent — demo, scalabilite & roadmap")
    add_bullets(s, [
        "Exemple : question operateur -> « Ou en est-on du narratif copinage cette semaine ? » -> l'agent appelle narrative_breakdown / narrative_timeline sur la fenetre demandee -> brief en 5 blocs (situation, acteurs, narratifs, ton, points de vigilance).",
        "Scalabilite : le meme schema d'agent fonctionne sans modification sur un autre fichier de crise — les fonctions d'analyse (src/analysis.py) sont generiques. Seules les constantes NARRATIVES et AGGRESSIVE_TERMS, propres a la crise Ultia/CNC, doivent etre reecrites pour un nouveau corpus.",
        "Roadmap multi-agents : l'Analyste (prototype actuel, factuel) -> le Stratege (recommande quand et sur quel narratif communiquer, pic vs decrue) -> le Redacteur (drafts de communiques, systematiquement soumis a validation humaine) -> un orchestrateur qui garantit qu'aucune sortie ne circule sans validation humaine finale.",
    ], font_size=16)
    footer(s, "Source : outputs/findings/fiche_agent.md")

    # ---------- Slide 12 : Limites & suite ----------
    s = add_blank_slide(prs)
    set_background(s, COLOR_WHITE)
    add_title(s, "Limites & suite")
    add_bullets(s, [
        "Le sentiment (negatif/neutre/positif) est une colonne pre-calculee du corpus, utilisee telle quelle, sans verification independante de sa methode de calcul.",
        "Les narratifs reposent sur des dictionnaires de mots-cles construits empiriquement : matching de surface, sensible aux paraphrases (faux negatifs) et aux mentions hors-sujet (faux positifs).",
        "Les categories de comptes et les scores de suspicion reposent sur des seuils heuristiques arbitraires (nombre de posts, part de retweets, followers) : un profil compatible avec de l'amplification ne prouve ni bot ni coordination organisee.",
        "Le corpus provient exclusivement de X/Twitter : aucune donnee d'autres plateformes (Twitch, autres reseaux, presse) n'est incluse, sauf mention indirecte dans les textes eux-memes.",
        "L'agent applique une regle anti-hallucination stricte (chiffres = appels d'outils), mais le risque d'hallucination residuel n'est pas nul : il est maitrise, pas elimine — toute sortie destinee a une communication externe doit rester validee par un humain.",
    ], font_size=16)
    footer(s, "Source : outputs/findings/synthese.md, coordination.md, semantique.md, narratifs.md, acteurs.md, fiche_agent.md")

    return prs


def main() -> None:
    prs = build()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))
    size_kb = OUT_PATH.stat().st_size / 1024
    print(f"Slides construites : {len(prs.slides.__iter__.__self__._sldIdLst)} slides attendues (12).")
    print(f"Nombre de slides effectif : {len(prs.slides._sldIdLst)}")
    print(f"Fichier : {OUT_PATH} ({size_kb:.1f} KB)")
    print(f"Figures embarquees ({len(FIGS_USED)}): {FIGS_USED}")


if __name__ == "__main__":
    main()
