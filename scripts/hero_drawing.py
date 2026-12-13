#!/usr/bin/env python3
"""Generate the hero ink drawing (inline SVG) of index.html.

Usage:  python3 scripts/hero_drawing.py           # print the SVG body
        python3 scripts/hero_drawing.py --write   # replace it inside index.html

Classes: k / k2 = ink strokes (drawn on load via pathLength), w = white inline,
blk / pap = black / paper fills, t1-t3 = Ben-Day tones, torii / dot1-3 = colour slots.
Every element in a g(d) group is animated with delay d seconds.
"""
import re
import sys
from pathlib import Path
out = []
def g(d): out.append(f'<g style="--d:{d}">')
def eg(): out.append('</g>')
def ink(d, c="k", extra=""):
    out.append(f'<path pathLength="1" class="{c}" d="{d}"{extra}/>')
def fill(d, c):
    fade = "" if c == "pap" else " fill-in"
    out.append(f'<path class="{c}{fade}" d="{d}"/>')
def shape(d, fc, c="k"):
    fill(d, fc); ink(d, c)
def raw(s): out.append(s)

def sparkle(cx, cy, s):
    a = s * .22
    return (f"M{cx} {cy-s} L{cx+a} {cy-a} L{cx+s} {cy} L{cx+a} {cy+a} L{cx} {cy+s} "
            f"L{cx-a} {cy+a} L{cx-s} {cy} L{cx-a} {cy-a} Z")

raw('''<defs>
  <pattern id="tone-light" width="6" height="6" patternUnits="userSpaceOnUse"><circle class="dot1" cx="3" cy="3" r="0.85"/></pattern>
  <pattern id="tone-mid" width="5" height="5" patternUnits="userSpaceOnUse"><circle class="dot2" cx="2.5" cy="2.5" r="1.25"/></pattern>
  <pattern id="tone-dark" width="4.5" height="4.5" patternUnits="userSpaceOnUse"><circle class="dot3" cx="2.25" cy="2.25" r="1.6"/>
  </pattern>
  <pattern id="tone-red" width="4.5" height="4.5" patternUnits="userSpaceOnUse"><circle class="dotred" cx="2.25" cy="2.25" r="1.55"/></pattern>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
  <mask id="sky-fade"><rect x="0" y="20" width="600" height="250" fill="url(#fade)"/></mask>
  <clipPath id="window-view"><path d="M88 490 V214 A212 174 0 0 1 512 214 V490 Z"/></clipPath>
</defs>''')

raw('<g clip-path="url(#window-view)">')
# sky screentone, denser at the top
raw('<rect class="t1 fill-in" style="--d:.45" x="80" y="20" width="440" height="250" mask="url(#sky-fade)"/>')

g(.7)  # planet
raw('<g id="planet">')                      # CSS: slow sway, spin on click
raw('<g transform="rotate(-18 190 118)">')
ink("M134 118 A56 12 0 0 1 246 118")
shape("M162 118 A28 28 0 1 1 218 118 A28 28 0 1 1 162 118 Z", "pap")
fill("M190 90 A28 28 0 0 1 190 146 A16 28 0 0 0 190 90 Z", "t3")
ink("M134 118 A56 12 0 0 0 246 118", "k", ' style="stroke-width:6"')
ink("M138 118 A52 10 0 0 0 242 118", "w")
raw('</g>')
raw('</g>')
for i, (cx, cy, s) in enumerate(((362, 92, 9), (262, 66, 6), (440, 138, 6), (130, 196, 5), (300, 120, 4))):
    raw(f'<g class="twinkle" style="--tw:{i * 0.55:.2f}s">')
    fill(sparkle(cx, cy, s), "blk")
    raw('</g>')
eg()

g(.9)  # cloud and birds
raw('<g class="drift">')
fill("M330 192 q-8 -18 14 -22 q4 -16 24 -12 q12 -14 30 -4 q20 -4 22 14 q14 4 8 18 Z", "blk")
ink("M330 192 q-8 -18 14 -22 q4 -16 24 -12 q12 -14 30 -4 q20 -4 22 14 q14 4 8 18 Z", "k2")
ink("M348 182 q4 -9 11 -5 q5 5 -2 7 M380 178 q6 -11 15 -5 q5 6 -4 9 M404 186 q4 -7 9 -3", "w")
ink("M296 198 H456", "k2")
raw('</g>')
raw('<g class="birds">')
ink("M236 150 q6 -6 12 0 q6 -6 12 0 M270 168 q4 -4 8 0 q4 -4 8 0", "k2")
raw('</g>')
eg()

g(.4)  # Gran Sasso
fill("M80 336 L130 300 L165 306 L200 262 L222 246 L240 228 L252 236 L264 222 L282 246 L300 240 L330 276 L372 292 L420 284 L470 300 L520 296 L520 430 L80 430 Z", "pap")
fill("M372 292 L420 284 L470 300 L520 296 L520 340 L372 340 Z", "t1")
fill("M264 222 L282 246 L300 240 L330 276 L372 292 L330 306 L292 292 L274 256 Z", "t2")
fill("M240 228 L252 236 L246 262 L234 256 Z", "t2")
fill("M222 246 L230 280 L196 300 L200 262 Z", "t1")
ink("M80 336 L130 300 L165 306 L200 262 L222 246 L240 228 L252 236 L264 222 L282 246 L300 240 L330 276 L372 292 L420 284 L470 300 L520 296")
ink("M232 240 l8 14 M246 238 l4 16 M262 232 l6 18 M210 258 l4 10 M292 248 l4 12", "k2")
eg()

g(.9)  # hill with Rocca Calascio, the octagonal church and a stone village
# Buildings first, extended below the ground line; the hill drawn after them hides
# their bases, so every wall meets the slope exactly where the outline cuts it.
shape("M150 368 V332 h3 v-4 h4 v4 h4 v-4 h3 V368 Z", "pap", "k2")
shape("M206 368 V330 h3 v-4 h4 v4 h4 v-4 h3 V368 Z", "pap", "k2")
shape("M172 366 V308 h5 v6 h5 v-6 h6 v6 h5 v-6 h5 V366 Z", "pap")
fill("M188 316 h10 V366 h-10 Z", "t2")
fill("M181 353 v-9 a3.5 3.5 0 0 1 7 0 v9 Z M183 320 h3 v9 h-3 Z M154 340 h3 v6 h-3 Z M210 338 h3 v6 h-3 Z", "blk")
ink("M164 340 h8 M198 338 h8", "k2")
shape("M240 388 V358 h22 V388 Z", "pap", "k2")
fill("M240 358 Q251 343 262 358 Z", "blk")
ink("M244 356 Q251 349 258 356", "w")
ink("M251 346 v-8", "k2")
fill("M248 360 h3 v6 h-3 Z", "blk")
shape("M80 400 Q140 350 190 352 Q240 354 300 412 L300 496 L80 496 Z", "pap")
fill("M238 362 Q272 380 300 412 L300 496 L258 496 Q272 430 238 362 Z", "t1")
for x, y in ((100, 400), (116, 390), (132, 384), (262, 392), (276, 400)):
    shape(f"M{x} {y+10} v-8 h12 v8 Z", "pap", "k2")
    fill(f"M{x-2} {y+2} L{x+6} {y-4} L{x+14} {y+2} Z", "blk")
    fill(f"M{x+4} {y+5} h3 v3 h-3 Z", "blk")
eg()

g(1.05)  # pagoda hill
shape("M318 372 Q392 304 470 318 Q496 324 520 340 L520 496 L318 496 Z", "pap")
fill("M318 372 Q342 352 366 336 L366 496 L318 496 Z", "t1")
tiers = [((412, 448, 302, 318), (394, 466, 304)), ((416, 444, 284, 298), (398, 462, 286)),
         ((419, 441, 267, 280), (402, 458, 269)), ((422, 438, 251, 263), (406, 454, 253)),
         ((424, 436, 236, 247), (410, 450, 238))]
for (bx0, bx1, by0, by1), (x0, x1, y) in tiers:
    shape(f"M{bx0} {by1} V{by0} H{bx1} V{by1}", "pap", "k2")
    cx = (bx0 + bx1) / 2
    fill(f"M{cx-2.5} {by0+4} h5 v{by1-by0-6} h-5 Z", "blk")
    roof = f"M{x0} {y} Q{x0+6} {y-4} {x0+12} {y-6} L{x1-12} {y-6} Q{x1-6} {y-4} {x1} {y} L{x1-7} {y+1.5} L{x0+7} {y+1.5} Z"
    fill(roof, "blk"); ink(roof, "k2")
    ink(f"M{x0+12} {y-3} L{x1-12} {y-3}", "w")
ink("M430 232 V206 M425 222 h10 M426 215 h8 M427 209 h6")
eg()

g(1.2)  # lake
shape("M80 434 Q300 424 520 434 V500 H80 Z", "pap")
fill("M318 440 Q420 433 520 440 L520 452 Q420 446 318 452 Z", "t2")
fill("M80 440 Q190 432 300 438 L300 448 Q190 444 80 450 Z", "t1")
raw('<g class="ripples">')
ink("M112 462 h40 M196 470 h60 M408 462 h50 M420 478 h40 M150 484 h30 M276 484 h30 M472 470 h30", "k2")
ink("M100 474 h30 M220 480 h26 M440 486 h40", "g")
raw('</g>')
eg()

g(1.4)  # torii, black with a white inline
kasagi = "M300 402 Q340 393 380 402 L382 395 Q340 384 298 395 Z"
fill(kasagi, "blk torii"); ink(kasagi, "k2")
ink("M306 397.5 Q340 390 374 397.5", "w")
for x in (315, 358):
    post = f"M{x} 403 h7 v67 h-7 Z"
    fill(post, "blk torii"); ink(post, "k2")
nuki = "M306 414 H374 V420 H306 Z M337 401 h6 v13 h-6 Z"
fill(nuki, "blk torii"); ink(nuki, "k2")
ink("M318.5 410 V466 M361.5 410 V466", "w")
ink("M318 476 q3 4 0 8 q-3 4 0 8 M362 476 q3 4 0 8 q-3 4 0 8 M306 488 h68", "g")
eg()

g(1.25)  # pine branch with black foliage pads
ink("M520 64 Q478 72 456 96 Q438 114 404 118 M470 86 Q480 104 496 110", "k", ' style="stroke-width:5"')
for p in ("M412 120 q-10 -10 2 -18 q4 -12 18 -8 q10 -8 20 2 q12 0 10 12 q6 10 -6 14 q-20 6 -44 -2 Z",
          "M480 112 q-8 -10 4 -16 q6 -10 18 -4 q10 0 10 10 q4 10 -8 12 q-14 4 -24 -2 Z",
          "M452 84 q-6 -10 6 -14 q8 -10 20 -2 q10 2 6 12 q-4 8 -16 8 q-10 0 -16 -4 Z"):
    fill(p, "blk"); ink(p, "k2")
ink("M420 112 l8 -6 M432 114 l8 -7 M446 110 l7 -6 M488 104 l6 -5 M498 108 l6 -5 M462 80 l6 -5 M472 82 l6 -5", "w")
eg()
raw('</g>')  # end window view

g(0)  # window frame: black moulding with a white inline
fill("M70 490 V210 A230 190 0 0 1 530 210 V490 H512 V214 A212 174 0 0 0 88 214 V490 Z", "blk")
ink("M70 490 V210 A230 190 0 0 1 530 210 V490")
ink("M88 490 V214 A212 174 0 0 1 512 214 V490")
ink("M79 490 V212 A221 182 0 0 1 521 212 V490", "w")
shape("M286 20 L314 20 L318 46 L282 46 Z", "pap")
ink("M292 28 H308", "k2")
eg()

g(.15)  # shutters: black, white slats
for x0, side in ((12, "l"), (538, "r")):
    raw(f'<g class="shutter shutter-{side}" id="shutter-{side}">')   # hinge on the window side
    fill(f"M{x0} 222 H{x0+50} V490 H{x0} Z", "blk")
    ink(f"M{x0} 222 H{x0+50} V490 H{x0} Z")
    ink(f"M{x0+6} 228 H{x0+44} V484 H{x0+6} Z", "w")
    slats = " ".join(f"M{x0+10} {y} L{x0+40} {y+5}" for y in range(240, 478, 12))
    ink(slats, "w")
    raw('</g>')
eg()


g(.35)  # sill, its shadow, and the black wainscot band
fill("M24 490 H576 V508 H24 Z", "blk")
ink("M24 490 H576 V508 H24 Z")
ink("M30 494.5 H570", "w")
fill("M30 508 H572 L566 522 H36 Z", "t2")
eg()

g(1.5)  # coffee
raw('<g id="cup">')
shape("M86 488 A38 6 0 1 1 162 488 A38 6 0 1 1 86 488 Z", "pap")
fill("M96 490 A28 3 0 0 0 152 490 L150 492 A26 3 0 0 1 98 492 Z", "t2")
shape("M98 446 H150 Q150 482 124 486 Q98 482 98 446 Z", "pap")
fill("M136 448 H150 Q150 480 126 486 Q142 474 136 448 Z", "t2")
fill("M100 447 A24 3.5 0 0 0 148 447 A24 3.5 0 0 0 100 447 Z", "blk")
ink("M150 456 q16 0 14 13 q-2 11 -16 9", "k", ' style="stroke-width:4"')
ink("M104 462 q20 6 42 0", "k2")
raw('</g>')
eg()
g(1.85)
raw('<g id="steam">')
raw('<g class="wisp" style="--wd:0s">'); ink("M114 438 q-9 -10 0 -20 q9 -10 0 -20", "k2"); raw('</g>')
raw('<g class="wisp" style="--wd:.35s">'); ink("M130 440 q-9 -10 0 -18 q9 -10 0 -18", "k2"); raw('</g>')
raw('<g class="wisp puff" style="--wd:.2s">'); ink("M122 440 q-7 -8 0 -16 q7 -8 0 -16", "k2"); raw('</g>')
raw('<g class="wisp puff" style="--wd:.55s">'); ink("M138 441 q-6 -7 0 -14 q6 -7 0 -14", "k2"); raw('</g>')
raw('</g>')
eg()

g(1.6)  # books, a manga volume on top
b1 = "M388 470 H516 V490 H388 Z"; fill(b1, "blk"); ink(b1)
ink("M400 474 V486 M496 475 h12 M496 480 h12 M496 485 h12 M410 480 h70", "w")
b2 = "M398 452 H506 V470 H398 Z"; shape(b2, "pap")
fill("M412 452 h8 V470 h-8 Z M488 452 h6 V470 h-6 Z", "blk")
b3 = "M408 436 H492 V452 H408 Z"; fill(b3, "t2"); ink(b3)
shape("M428 439 h40 v10 h-40 Z", "pap", "k2")
eg()
g(1.75)  # d20 (clickable from the page: see .d20-hit in index.html)
raw('<g id="d20">')
hexd = "M449 404 L465 413 L465 429 L449 438 L433 429 L433 413 Z"
fill(hexd, "pap")
raw(f'<path class="d20-dots" d="{hexd}"/>')
ink(hexd)
fill("M449 413 L459 427 L439 427 Z", "blk d20-face")
ink("M449 413 L449 404 M449 413 L465 413 M449 413 L433 413 M459 427 L465 413 M459 427 L465 429 M459 427 L449 438 M439 427 L433 413 M439 427 L433 429 M439 427 L449 438", "k2")
raw('</g>')
eg()

svg = "\n".join(out)
if "--write" in sys.argv:
    index = Path(__file__).resolve().parent.parent / "index.html"
    html = index.read_text(encoding="utf-8")
    a = html.index("<defs>", html.index('class="hero-art"'))
    b = html.rindex("\n", a, html.index("</svg>", a))
    index.write_text(html[:a] + svg + html[b:], encoding="utf-8")
    print("hero drawing written into index.html")
else:
    print(svg)
