#!/usr/bin/env python3
"""Edits Chuy asked for on 10 Dec 2026 (voice notes):
1. Remove all meta-comments/notes from the post images (footer annotations).
2. Remove 'Te leo en comentarios' everywhere; CTA becomes a rotating,
   random-style question (¿Tú qué opinas? / ¿Tú crees que se diga así? ...).
3. Gemini slide: no process notes in the image, just the post content.
"""
import re

SERIE = "/home/hatch/workspace/legal-english/serie-30-dias-legal-english.md"
BUILD = "/home/hatch/workspace/legal-english/build-comparacion.py"
CAPTION = "/home/hatch/workspace/legal-english/comparacion-ia-amparo/post/caption-comparacion.txt"
MEMORY = "/home/hatch/MEMORY.md"

STD_POOL = [
    "¿Tú qué opinas?",
    "¿Tú crees que se diga así?",
    "¿Tú cómo lo dirías?",
    "¿Te suena bien así, o tú qué piensas?",
    "¿Tú qué piensas?",
    "¿Será o no será?",
]
MULTI_POOL = [
    "¿Tú qué piensas? ¿Será o no será?",
    "¿Tú qué opinas? ¿Cuál te late más?",
    "¿Tú crees que sea así, o tú qué piensas?",
]

# ---------------------------------------------------------------- serie 30 días
s = open(SERIE, encoding="utf-8").read()

old_rule = """- **Todos los posts terminan con el CTA invitador**, adaptado al término:
  > Yo le pregunté a la IA cómo se dice y me dijo esto. ¿Tú crees que se diga así, o tú qué piensas? Te leo en comentarios. 👇"""
new_rule = """- **Todos los posts terminan con una pregunta invitadora, SIEMPRE VARIADA Y AL AZAR** (nunca la misma dos veces seguidas y NUNCA "Te leo en comentarios" — eso lo dijo Chuy jugando, no va). El cierre es: "Yo le pregunté a la IA cómo se dice y me dijo esto." + una pregunta distinta cada vez, del estilo:
  > ¿Tú qué opinas? / ¿Tú crees que se diga así? / ¿Tú cómo lo dirías? / ¿Te suena bien así, o tú qué piensas? / ¿Tú qué piensas? / ¿Será o no será?"""
if old_rule in s:
    s = s.replace(old_rule, new_rule)

old_multi_note = """Esos 6 posts llevan el formato especial: "Le pregunté a Grok, a Gemini, a ChatGPT y a Muse cómo se dice [término] en inglés y me dieron estos resultados... ¿Tú qué piensas? ¿Será o no será? Te leo en comentarios. 👇\""""
new_multi_note = """Esos 6 posts llevan el formato especial: "Le pregunté a Grok, a Gemini, a ChatGPT y a Muse cómo se dice [término] en inglés y me dieron estos resultados..." + una pregunta invitadora variada (por ejemplo: "¿Tú qué piensas? ¿Será o no será?" / "¿Tú qué opinas? ¿Cuál te late más?"). Nunca "Te leo en comentarios"."""
if old_multi_note in s:
    s = s.replace(old_multi_note, new_multi_note)

# standard CTAs, rotating pool
std_pat = re.compile(
    r"Yo le pregunté a la IA cómo se dice(?:n estos términos)? y me dijo esto\. "
    r"¿Tú crees que se diga así, o tú qué piensas\? Te leo en comentarios\. 👇"
)
n = [0]
def std_repl(m):
    lead = m.group(0).split("¿Tú crees")[0]
    out = lead + STD_POOL[n[0] % len(STD_POOL)]
    n[0] += 1
    return out
s, cnt_std = std_pat.subn(std_repl, s)

# multi-AI CTAs, rotating pool
multi_pat = re.compile(r"¿Tú qué piensas\? ¿Será o no será\? Te leo en comentarios\. 👇")
m = [0]
def multi_repl(_):
    out = MULTI_POOL[m[0] % len(MULTI_POOL)]
    m[0] += 1
    return out
s, cnt_multi = multi_pat.subn(multi_repl, s)

assert "Te leo en comentarios. 👇" not in s, "still has CTA with 'Te leo en comentarios'"
open(SERIE, "w", encoding="utf-8").write(s)
print(f"serie: {cnt_std} standard CTAs + {cnt_multi} multi CTAs rotados")

# ---------------------------------------------------------------- build script (images)
b = open(BUILD, encoding="utf-8").read()

# 1. footer: drop the note, keep only page number
old_footer = """def footer(draw, num, total, note=None):
    y = H - 78
    if note:
        draw.text((70, y - 6), note, font=font(SANS, 24), fill=MUTED)
    draw.text((W - 70 - 90, y - 6), f"{num} / {total}", font=font(SANS, 24), fill=MUTED)"""
new_footer = """def footer(draw, num, total, note=None):
    # Sin comentarios ni notas en la imagen: solo el número de lámina.
    y = H - 78
    draw.text((W - 70 - 90, y - 6), f"{num} / {total}", font=font(SANS, 24), fill=MUTED)"""
assert old_footer in b, "footer not found"
b = b.replace(old_footer, new_footer)

# 2. cover CTA: varied question, no 'Te leo en comentarios'
old_cta = '"¿Tú qué piensas? ¿Será o no será? Te leo en comentarios.",'
new_cta = '"¿Tú qué opinas? ¿Crees que se diga así?",'
assert old_cta in b, "cover CTA not found"
b = b.replace(old_cta, new_cta)

# 3. Gemini slide: no process notes inside the image
old_gem = '''    "La captura de Gemini salió en blanco: solo se ve el encabezado, sin la respuesta.",'''
new_gem = '''    "Lo que dijo Gemini:",'''
assert old_gem in b, "gemini kicker not found"
b = b.replace(old_gem, new_gem)

old_gem2 = '''        ("body", "Esto es el resumen de lo que respondió en el chat en vivo (no una captura):"),
'''
assert old_gem2 in b, "gemini body not found"
b = b.replace(old_gem2, "")

old_gem3 = '''        ("body", "Para tener su captura como las demás, hay que volver a abrir su chat y guardar el PDF con la respuesta visible."),
        ("body", "Chat original: gemini.google.com/app/5baa70ba80c577ee"),
'''
assert old_gem3 in b, "gemini tail not found"
b = b.replace(old_gem3, "")

b = re.sub(r',\n(\s*)note="[^"]*"\)', ')', b)
assert "Te leo en comentarios" not in b
assert "Transcripción fiel" not in b
open(BUILD, "w", encoding="utf-8").write(b)
print("build script actualizado (sin notas, CTA variado)")

# ---------------------------------------------------------------- caption
c = open(CAPTION, encoding="utf-8").read()
c = c.replace(
    "¿Tú qué piensas? ¿Será o no será? Te leo en comentarios. 👇",
    "¿Tú qué opinas? ¿Crees que se diga así?",
)
assert "Te leo en comentarios" not in c
open(CAPTION, "w", encoding="utf-8").write(c)
print("caption actualizado")

# ---------------------------------------------------------------- memory (regla permanente)
mem = open(MEMORY, encoding="utf-8").read()
rule = """
## Reglas de contenido — Legal English para abogados (10 dic 2026, corrección de Chuy)
- **CTA de la serie: NUNCA "Te leo en comentarios".** Chuy lo dijo jugando, no va en las publicaciones. El cierre es siempre una pregunta invitadora, VARIADA Y AL AZAR cada vez: "¿Tú qué opinas?", "¿Tú crees que se diga así?", "¿Tú cómo lo dirías?", "¿Te suena bien así, o tú qué piensas?", "¿Tú qué piensas?", "¿Será o no será?". Nunca la misma dos veces seguidas.
- **En las imágenes no van comentarios ni notas del proceso** (nada de "transcripción fiel", "la captura salió en blanco", etc.): solo la publicación. Los detalles del proceso van en el chat, no en la imagen.
- **Imágenes de referencia de la comparación amparo (10 dic 2026):** 4 versiones, una generada con cada motor — Grok, Gemini, ChatGPT y Claude — para elegir cuál incorporar al post.
"""
if "NUNCA \"Te leo en comentarios\"" not in mem:
    mem = mem.rstrip("\n") + "\n" + rule
    open(MEMORY, "w", encoding="utf-8").write(mem)
    print("MEMORY.md actualizado con la regla del CTA")
else:
    print("regla ya estaba en MEMORY.md")
