#!/usr/bin/env python3
"""Sum up 28 November 2026 world news in one image.

Deterministic, standard-library-only program. Run:
    python3 main.py
It writes a 1024x1024 PNG to /output/entry.png (or ./entry.png
if /output cannot be written). No network, no fonts, no randomness:
all lettering is drawn with a small built-in 5x7 bitmap font.

Stories (all reported on 28 November 2026):
 1. Ukraine - record drone night (Reuters; Ukraine Air Force figures).
 2. Taiwan - nine-in-one local elections, DPP gains (Reuters, Guardian).
 3. Afghanistan - blast beside a school in Asadabad, Kunar (AP, UPI).
 4. Australia - Victoria state election, Coalition landslide (Reuters, ABC).
 5. Gaza - strike kills 2 MSF staff at a clinic, condemned 28 Nov (AP, MSF).
 6. Israel - Netanyahu offers Eisenkot first turn as PM in unity deal.
"""
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024
BG = (16, 28, 46)
PANEL = (27, 47, 71)
WHITE = (245, 247, 250)
MUTED = (176, 196, 214)
GOLD = (240, 196, 90)

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
}


def px(img, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i:i + 3] = bytes(c)


def rect(img, x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        s = (yy * W + x0) * 3
        img[s:s + len(row)] = row


def circle(img, cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        rect(img, cx - dx, cy + dy, 2 * dx + 1, 1, c)


def ring(img, cx, cy, r, c, bg):
    circle(img, cx, cy, r, c)
    circle(img, cx, cy, max(1, r - 3), bg)


def line(img, x0, y0, x1, y1, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        px(img, round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(img, x, y, s, scale, c):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for r, row in enumerate(glyph):
            for col, bit in enumerate(row):
                if bit == "1":
                    rect(img, cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def wrap(text, max_chars):
    lines = []
    cur = ""
    for word in text.split(" "):
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        elif cur:
            cur = cur + " " + word
        else:
            cur = word
    if cur:
        lines.append(cur)
    return lines


def icon(img, kind, ix, iy, c):
    if kind == "drone":
        rect(img, ix + 18, iy + 24, 20, 8, c)
        for ox, oy in ((0, 0), (44, 0), (0, 44), (44, 44)):
            circle(img, ix + 6 + ox, iy + 6 + oy, 6, c)
        line(img, ix + 22, iy + 24, ix + 10, iy + 10, c)
        line(img, ix + 34, iy + 24, ix + 46, iy + 10, c)
        line(img, ix + 22, iy + 32, ix + 10, iy + 46, c)
        line(img, ix + 34, iy + 32, ix + 46, iy + 46, c)
    elif kind == "ballot":
        rect(img, ix + 6, iy + 14, 44, 34, c)
        rect(img, ix + 10, iy + 18, 36, 26, PANEL)
        line(img, ix + 14, iy + 32, ix + 24, iy + 42, WHITE)
        line(img, ix + 24, iy + 42, ix + 44, iy + 20, WHITE)
    elif kind == "school":
        line(img, ix + 4, iy + 26, ix + 28, iy + 6, c)
        line(img, ix + 28, iy + 6, ix + 52, iy + 26, c)
        rect(img, ix + 10, iy + 26, 36, 22, c)
        rect(img, ix + 22, iy + 34, 12, 14, PANEL)
    elif kind == "vote":
        ring(img, ix + 28, iy + 28, 22, c, PANEL)
        line(img, ix + 16, iy + 28, ix + 25, iy + 37, WHITE)
        line(img, ix + 25, iy + 37, ix + 40, iy + 18, WHITE)
    elif kind == "cross":
        rect(img, ix + 22, iy + 6, 12, 44, c)
        rect(img, ix + 6, iy + 22, 44, 12, c)
    elif kind == "unity":
        ring(img, ix + 20, iy + 28, 16, c, PANEL)
        ring(img, ix + 36, iy + 28, 16, c, PANEL)


PANELS = [
    ((231, 76, 60), "UKRAINE", "RECORD DRONE NIGHT", "drone",
     "RUSSIA SAYS IT DOWNED 1,246 DRONES. UKRAINE SAYS 162 WERE LAUNCHED, 141 DOWNED. 9 PEOPLE KILLED."),
    ((46, 204, 113), "TAIWAN", "TAIWAN VOTES", "ballot",
     "THE RULING DPP MAKES GAINS IN LOCAL ELECTIONS. TAIPEI MAYOR CHIANG WAN-AN IS RE-ELECTED. A NUCLEAR VOTE IS HELD TOO."),
    ((243, 156, 18), "AFGHANISTAN", "SCHOOL BLAST IN KUNAR", "school",
     "A BLAST BESIDE A SCHOOL IN ASADABAD KILLS 10 AND INJURES 110 PEOPLE, MANY OF THEM CHILDREN."),
    ((52, 152, 219), "AUSTRALIA", "VICTORIA TURNS BLUE", "vote",
     "THE COALITION WINS IN A LANDSLIDE, ENDING 12 YEARS OF LABOR RULE. JESS WILSON IS SET TO LEAD."),
    ((155, 89, 182), "GAZA", "MSF CLINIC STRIKE", "cross",
     "AN ISRAELI STRIKE KILLS 2 MSF STAFF AT A GAZA CLINIC. MSF CONDEMNS THE ATTACK."),
    ((26, 188, 156), "ISRAEL", "UNITY DEAL OFFERED", "unity",
     "NETANYAHU OFFERS RIVAL EISENKOT THE FIRST TURN AS PRIME MINISTER IN A UNITY GOVERNMENT DEAL."),
]


def panel(img, x, y, color, kicker, headline, kind, body):
    rect(img, x, y, 472, 232, PANEL)
    rect(img, x, y, 472, 6, color)
    draw_text(img, x + 20, y + 20, kicker, 2, color)
    icon(img, kind, x + 396, y + 14, color)
    for i, ln in enumerate(wrap(headline, 30)):
        draw_text(img, x + 20, y + 50 + i * 17, ln, 2, WHITE)
    for i, ln in enumerate(wrap(body, 30)[:4]):
        draw_text(img, x + 20, y + 104 + i * 17, ln, 2, MUTED)
    draw_text(img, x + 20, y + 198, "28 NOV 2026", 2, GOLD)


def chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data
            + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def write_png(img, path):
    raw = b"".join(b"\x00" + bytes(img[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)
    return len(png)


def main():
    img = bytearray(W * H * 3)
    rect(img, 0, 0, W, H, BG)
    title = "28 NOVEMBER 2026"
    draw_text(img, (W - text_w(title, 5)) // 2, 30, title, 5, WHITE)
    sub = "THE WORLD IN ONE IMAGE"
    draw_text(img, (W - text_w(sub, 3)) // 2, 82, sub, 3, GOLD)
    dateline = "SATURDAY - SIX STORIES - ONE DAY"
    draw_text(img, (W - text_w(dateline, 2)) // 2, 118, dateline, 2, MUTED)
    rect(img, 0, 148, W, 4, GOLD)
    for i, (color, kicker, headline, kind, body) in enumerate(PANELS):
        x = 24 + (i % 2) * 504
        y = 166 + (i // 2) * 248
        panel(img, x, y, color, kicker, headline, kind, body)
    src = "SOURCES: REUTERS, AP, THE GUARDIAN, AL JAZEERA, ABC, MSF"
    draw_text(img, (W - text_w(src, 2)) // 2, 922, src, 2, MUTED)
    note = "FIGURES ARE AS REPORTED ON 28 NOVEMBER 2026."
    draw_text(img, (W - text_w(note, 2)) // 2, 950, note, 2, MUTED)
    try:
        out = Path("/output/entry.png")
        out.parent.mkdir(parents=True, exist_ok=True)
        size = write_png(img, out)
    except OSError:
        out = Path("entry.png")
        size = write_png(img, out)
    print(f"Wrote {out} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
