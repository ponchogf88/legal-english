#!/usr/bin/env python3
"""Build the amparo multi-AI comparison post images (1080x1350 + Reel cover).
Faithful transcriptions of the PDF captures in comparacion-ia-amparo/.
Gemini's PDF capture came out blank, so its slide is an honest summary + note.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

OUT = "/home/hatch/workspace/legal-english/comparacion-ia-amparo/post"
import os
os.makedirs(OUT, exist_ok=True)

W, H = 1080, 1350
BG = (250, 247, 241)
INK = (34, 48, 62)
MUTED = (90, 107, 122)
GOLD = (169, 133, 50)
CARD = (255, 255, 255)
BORDER = (227, 218, 203)
NAVY = (34, 48, 62)
LIGHT_LINE = (226, 220, 210)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Logos oficiales (Wikimedia Commons, arte oficial de cada marca).
LOGOS_DIR = "/home/hatch/workspace/legal-english/comparacion-ia-amparo/logos"
LOGOS = {
    "GROK": f"{LOGOS_DIR}/grok-mark.png",
    "CHATGPT": f"{LOGOS_DIR}/chatgpt.png",
    "GEMINI": f"{LOGOS_DIR}/gemini-icon.png",
    "CLAUDE": f"{LOGOS_DIR}/claude.png",
}

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, max_w):
    """Greedy wrap by words using pixel width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def para(draw, text, fnt, x, y, max_w, fill=INK, spacing=10):
    lh = fnt.size + spacing
    for ln in wrap(draw, text, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y

def header(draw, kicker, title_lines, subtitle=None):
    draw.text((70, 48), kicker, font=font(SANS_B, 26), fill=GOLD)
    y = 86
    for ln in title_lines:
        draw.text((70, y), ln, font=font(SERIF_B, 48), fill=INK)
        y += 56
    if subtitle:
        y += 4
        y = para(draw, subtitle, font(SANS, 28), 70, y, W - 140, fill=MUTED, spacing=8)
    # gold rule
    draw.line([(70, y + 14), (W - 70, y + 14)], fill=GOLD, width=3)
    return y + 36

def footer(draw, num, total, note=None):
    # Sin comentarios ni notas en la imagen: solo el número de lámina.
    y = H - 78
    draw.text((W - 70 - 90, y - 6), f"{num} / {total}", font=font(SANS, 24), fill=MUTED)

def ai_chip(im, draw, x, y, name, color):
    # Logo oficial en una baldosa blanca + nombre a la derecha.
    TILE = 44
    draw.rounded_rectangle([x, y, x + TILE, y + TILE], radius=12,
                           fill=CARD, outline=BORDER, width=2)
    path = LOGOS.get(name)
    if path and os.path.exists(path):
        logo = Image.open(path).convert("RGBA")
        lh = 32
        lw = int(logo.width * lh / logo.height)
        logo = logo.resize((lw, lh), Image.LANCZOS)
        im.paste(logo, (x + (TILE - lw) // 2, y + (TILE - lh) // 2), logo)
    draw.text((x + TILE + 12, y + 4), name, font=font(SANS_B, 34), fill=INK)
    return y

def card(draw, x, y, w, h, radius=18):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=CARD,
                           outline=BORDER, width=2)

# ---------------------------------------------------------------- cover (single image)
def build_cover():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    y = header(d, "LEGAL ENGLISH PARA ABOGADOS",
               ["¿Cómo se dice", "“juicio de amparo”", "en inglés?"],
               "Les pregunté a Grok, Gemini, ChatGPT y Muse. Esto dijeron:")
    cards = [
        ("GROK", (17, 17, 17), "“writ of amparo”",
         "La traducción estándar. Cita los arts. 103 y 107 y la Ley de Amparo. Paralelos en EE. UU.: habeas corpus, injunctive relief y § 1983."),
        ("CHATGPT", (15, 123, 108), "“amparo proceeding”",
         "La mejor opción. Advierte: no lo traduzcan solo como habeas corpus; el amparo es mucho más amplio."),
        ("GEMINI", (43, 108, 176), "“amparo proceeding” / “writ of amparo”",
         "Suma dos paralelos que los demás no mencionaron: certiorari y mandamus."),
        ("CLAUDE", (196, 106, 43), "“amparo proceeding” / “amparo lawsuit”",
         "“Amparo is a Swiss Army knife; the US uses a toolbox with a separate tool for each job.”"),
    ]
    cy = y
    for name, color, quote, body in cards:
        # measure body height
        bf = font(SANS, 26)
        blines = wrap(d, body, bf, W - 140 - 40)
        ch = 38 + 38 + len(blines) * 34 + 22
        card(d, 70, cy, W - 140, ch)
        ai_chip(im, d, 96, cy + 14, name, color)
        qy = para(d, quote, font(SERIF_B, 29), 96, cy + 60, W - 140 - 52, fill=INK, spacing=6)
        para(d, body, bf, 96, qy + 4, W - 140 - 52, fill=MUTED, spacing=6)
        cy += ch + 14
    # consensus band
    by = cy + 4
    d.rounded_rectangle([70, by, W - 70, by + 108], radius=18, fill=NAVY)
    para(d, "Las 4 coinciden: no hay un equivalente único en EE. UU.",
         font(SANS_B, 28), 96, by + 18, W - 140 - 52, fill=(255, 255, 255), spacing=6)
    d.text((96, by + 66), "¿Tú qué opinas? ¿Crees que se diga así?",
           font=font(SANS, 26), fill=(214, 222, 230))
    d.text((70, H - 52), "Chuy Gtz  ·  Legal English para abogados",
           font=font(SANS, 24), fill=MUTED)
    im.save(f"{OUT}/01-portada-resumen-1080x1350.png")
    print("cover ok, bottom band at", by)

# ---------------------------------------------------------------- generic AI slide
def ai_slide(num, name, color, kicker_q, blocks, note=None):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((70, 56), "LEGAL ENGLISH PARA ABOGADOS  ·  COMPARACIÓN 4 IAs",
           font=font(SANS_B, 24), fill=GOLD)
    ai_chip(im, d, 70, 104, name, color)
    y = 158
    y = para(d, kicker_q, font(SERIF, 34), 70, y, W - 140, fill=INK, spacing=8)
    d.line([(70, y + 16), (W - 70, y + 16)], fill=GOLD, width=3)
    y += 42
    for kind, text in blocks:
        if kind == "lead":
            y = para(d, text, font(SERIF_B, 31), 70, y, W - 140, fill=INK, spacing=8)
            y += 10
        elif kind == "body":
            y = para(d, text, font(SANS, 29), 70, y, W - 140, fill=INK, spacing=8)
            y += 10
        elif kind == "sub":
            y = para(d, text, font(SANS_B, 29), 70, y, W - 140, fill=INK, spacing=8)
            y += 6
        elif kind == "bullet":
            y = para(d, "•  " + text, font(SANS, 29), 70, y, W - 140, fill=INK, spacing=8)
            y += 4
        elif kind == "table":
            # rows: list of (left, right)
            for left, right in text:
                lf, rf = font(SANS, 27), font(SANS_B, 27)
                ll = wrap(d, left, lf, 480)
                rl = wrap(d, right, rf, 380)
                rh = max(len(ll), len(rl)) * 35
                ly = y
                for ln in ll:
                    d.text((70, ly), ln, font=lf, fill=INK)
                    ly += 35
                ry = y
                for ln in rl:
                    d.text((580, ry), ln, font=rf, fill=INK)
                    ry += 35
                y += rh + 12
                d.line([(70, y - 2), (W - 70, y - 2)], fill=LIGHT_LINE, width=2)
                y += 10
        elif kind == "quote":
            y = para(d, text, font(SERIF, 30), 70, y, W - 140, fill=(60, 70, 82), spacing=8)
            y += 10
        elif kind == "qbox":
            qf = font(SANS, 28)
            qlines = wrap(d, text, qf, W - 140 - 56)
            bh = 30 + len(qlines) * 36 + 26
            d.rounded_rectangle([70, y, W - 70, y + bh], radius=16, outline=BORDER, width=2, fill=CARD)
            d.text((96, y + 16), "LA PREGUNTA QUE LES HICE A LAS 4:",
                   font=font(SANS_B, 24), fill=GOLD)
            yy = y + 52
            for ln in qlines:
                d.text((96, yy), ln, font=qf, fill=INK)
                yy += 36
            y += bh + 10
    footer(d, num, 5, note)
    im.save(f"{OUT}/{num:02d}-{name.lower()}.png")
    print(name, "ok, end y =", y)

build_cover()

ai_slide(2, "GROK", (17, 17, 17),
    "“Writ of amparo” (or “amparo proceeding” / “amparo action”) is the standard English translation.",
    [
        ("body", "“Amparo” literally means protection or shelter. The juicio de amparo is Mexico’s specialized constitutional remedy that allows individuals (and, in certain cases, legal entities) to challenge laws, administrative acts, omissions, or judicial decisions by authorities that violate human rights recognized in the Mexican Constitution or international treaties to which Mexico is a party. It is regulated mainly by Articles 103 and 107 of the Mexican Constitution and the Ley de Amparo."),
        ("sub", "Equivalent in the United States?"),
        ("lead", "There is no direct equivalent."),
        ("body", "Multiple comparative law sources describe the Mexican juicio de amparo as a distinctive institution with no true counterpart in the U.S. common-law system."),
        ("body", "The closest functional parallels are a combination of:"),
        ("bullet", "Habeas corpus (especially for liberty and detention issues)"),
        ("bullet", "Injunctive relief against unconstitutional government action"),
        ("bullet", "Civil rights actions under 42 U.S.C. § 1983, together with ordinary judicial review of the constitutionality of…"),
    ])

ai_slide(3, "CHATGPT", (15, 123, 108),
    "“Juicio de amparo” is best translated as “amparo proceeding” or “amparo action.”",
    [
        ("body", "For someone unfamiliar with Mexican law, you can explain it as “a Mexican legal proceeding to protect constitutional and treaty-based human rights.” English sources also use “writ of amparo,” although proceeding more precisely describes the juicio as a whole."),
        ("sub", "The United States has no single exact equivalent."),
        ("body", "The closest functional comparison depends on what protection is being sought:"),
        ("table", [
            ("Challenging unlawful detention", "Habeas corpus"),
            ("Challenging violations of federal rights by state or local officials", "Civil rights action under 42 U.S.C. § 1983"),
            ("Seeking a court order to stop unconstitutional government conduct", "Action seeking injunctive relief"),
        ]),
        ("lead", "Avoid translating it simply as “habeas corpus”: Mexican amparo has a much broader scope, including challenges to laws, judicial decisions, and administrative actions."),
    ])

ai_slide(4, "GEMINI", (43, 108, 176),
    "Lo que dijo Gemini:",
    [
        ("bullet", "Lo deja en español: “amparo proceeding” o “writ of amparo”."),
        ("bullet", "Agrega dos paralelos que los demás no mencionaron: certiorari y mandamus."),
        ("bullet", "Hasta ofreció darte la versión de una frase para video."),
        ("qbox", "“How do you say ‘juicio de amparo’ in English? Is there an equivalent of the Mexican juicio de amparo in the United States, and if so, what is it called? Please explain briefly.”"),
    ])

ai_slide(5, "CLAUDE", (196, 106, 43),
    "In English: “amparo proceeding” or “amparo lawsuit”.",
    [
        ("body", "In formal writing, keep the original and gloss it: juicio de amparo (a constitutional rights protection proceeding)."),
        ("sub", "US equivalent: there is no single one."),
        ("body", "Its functions are spread across several remedies:"),
        ("table", [
            ("Challenging unlawful detention", "Writ of habeas corpus"),
            ("Suing state or local officials for rights violations", "Section 1983 action (42 U.S.C. § 1983)"),
            ("Stopping an act, like la suspensión", "TRO or preliminary injunction"),
            ("Challenging a law’s constitutionality", "Declaratory judgment plus injunction"),
            ("Challenging federal agency action (amparo indirecto)", "Judicial review under the Administrative Procedure Act"),
            ("Reviewing a final judgment (amparo directo)", "Appeal, then possibly habeas or certiorari"),
        ]),
        ("quote", "Analogy: “Amparo is a Swiss Army knife; the US uses a toolbox with a separate tool for each job.”"),
    ])

# ---------------------------------------------------------------- Reel cover 1080x1920
im = Image.new("RGB", (1080, 1920), NAVY)
d = ImageDraw.Draw(im)
d.text((80, 150), "LEGAL ENGLISH", font=font(SANS_B, 40), fill=(212, 175, 105))
d.text((80, 200), "PARA ABOGADOS", font=font(SANS_B, 40), fill=(212, 175, 105))
y = 330
for ln in ["¿Cómo se dice", "“juicio de", "amparo”", "en inglés?"]:
    d.text((80, y), ln, font=font(SERIF_B, 96), fill=(255, 255, 255))
    y += 112
d.line([(80, y + 30), (1000, y + 30)], fill=(212, 175, 105), width=4)
y += 90
y = para(d, "Le pregunté a Grok, a Gemini, a ChatGPT y a Muse. Las 4 coincidieron en algo:",
         font(SANS, 40), 80, y, 920, fill=(214, 222, 230), spacing=10)
y += 30
y = para(d, "En EE. UU. no hay un equivalente único.",
         font(SERIF_B, 52), 80, y, 920, fill=(255, 255, 255), spacing=10)
y += 60
for nm in ["GROK", "CHATGPT", "GEMINI", "CLAUDE"]:
    d.text((80, y), "•  " + nm, font=font(SANS_B, 40), fill=(255, 255, 255))
    y += 64
y += 60
y = para(d, "¿Tú qué piensas? ¿Será o no será?",
         font(SANS, 38), 80, y, 920, fill=(212, 175, 105), spacing=8)
d.text((80, 1920 - 90), "Chuy Gtz  ·  Desliza para ver las 4 respuestas",
       font=font(SANS, 28), fill=(180, 192, 204))
im.save(f"{OUT}/00-portada-reel-1080x1920.png")
print("reel cover ok")
