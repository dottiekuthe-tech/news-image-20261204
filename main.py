"""Front page for Friday 4 December 2026.

Draws a newspaper front page — masthead, date line, one lead story and
five more stories with a day-in-numbers panel — and writes a deterministic
1024x1024 PNG to /output/entry.png.

Everything is drawn with the Python standard library only: the PNG is
encoded by hand (zlib + struct) and the type is set in a small 5x7 bitmap
font defined below. No network, no randomness, no timestamps, so repeated
runs write identical bytes.

The six stories, each first reported or confirmed on 4 December 2026 (UTC):
  1. Edmundo Gonzalez returns to Venezuela after two years in exile (AP).
  2. Iran takes the US naval blockade to the UN Security Council (BBC/ANI).
  3. Russia summons the UK and French envoys over a fake call transcript,
     which London and Paris call disinformation (Reuters).
  4. Gadi Eisenkot promises a new Israeli government next week and rejects
     Netanyahu's unity offer (AFP/Xinhua).
  5. Bitcoin's sharpest daily sell-off in four years; it breaks below
     $50,000 (TradingView/CoinDesk/Glassnode).
  6. A Seoul appeals court cuts ex-president Yoon Suk Yeol's drone-case
     sentence from 30 to 23 years (Reuters/Yonhap).
"""

import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (176, 32, 32)
BLUE = (28, 58, 108)
GREY = (112, 108, 98)

# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, '#' = ink, '.' = paper.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
}

# The canvas: RGB bytes, paper coloured.
buf = bytearray(PAPER * W * H)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, color)


def hline(x, y, w, color, thick=1):
    rect(x, y, w, thick, color)


def vline(x, y, h, color, thick=1):
    rect(x, y, thick, h, color)


def text_width(s, scale):
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def draw_text(s, x, y, scale, color):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x - scale if s else 0


def draw_centered(s, y, scale, color):
    draw_text(s, (W - text_width(s, scale)) // 2, y, scale, color)


def wrap(s, max_w, scale):
    lines = []
    line = ""
    for word in s.split(" "):
        trial = word if not line else line + " " + word
        if text_width(trial, scale) <= max_w:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_para(s, x, y, max_w, scale, color, leading, max_lines=None):
    lines = wrap(s, max_w, scale)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, line in enumerate(lines):
        draw_text(line, x, y + i * leading, scale, color)
    return y + len(lines) * leading


def story_cell(x, y, w, kicker, headline, body, accent=None):
    draw_text(kicker, x, y, 1, RED)
    hy = y + 14
    lines = wrap(headline, w, 2)
    for i, line in enumerate(lines[:2]):
        draw_text(line, x, hy + i * 17, 2, INK)
    by = hy + len(lines[:2]) * 17 + 6
    draw_para(body, x, by, w, 1, INK, 11, max_lines=5)
    if accent:
        draw_text(accent, x, y + 118, 2, RED)


def png_bytes():
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(buf[yy * W * 3:(yy + 1) * W * 3])
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    # Masthead.
    hline(40, 24, 944, INK, 3)
    hline(40, 30, 944, INK, 1)
    draw_centered("THE WORLD TODAY", 48, 7, INK)
    draw_centered("FRIDAY, 4 DECEMBER 2026", 112, 2, INK)
    hline(40, 140, 944, INK, 2)
    hline(40, 146, 944, INK, 1)

    # Lead story: Gonzalez returns to Venezuela.
    draw_text("VENEZUELA", 40, 162, 2, RED)
    draw_text("GONZALEZ RETURNS HOME", 40, 186, 4, INK)
    draw_text("AFTER TWO YEARS IN EXILE", 40, 218, 4, INK)
    hline(40, 252, 944, RED, 2)
    draw_para(
        "OPPOSITION LEADER EDMUNDO GONZALEZ LANDED IN CARACAS ON A FLIGHT "
        "FROM SPAIN, GREETED BY NOBEL LAUREATE MARIA CORINA MACHADO AND "
        "CROWDS CHANTING 'ELECTIONS NOW'. THE 77-YEAR-OLD, RECOGNISED AS THE "
        "TRUE WINNER OF THE 2024 ELECTION, FLED AN ARREST WARRANT IN "
        "SEPTEMBER 2024.",
        40, 268, 944, 2, INK, 20, max_lines=5)
    hline(40, 380, 944, INK, 2)

    # Grid: two columns, three rows.
    col_w = 452
    rows = [
        (400, [
            ("UNITED NATIONS",
             "IRAN TAKES U.S. BLOCKADE TO THE U.N.",
             "TEHRAN URGED THE SECURITY COUNCIL TO DEMAND WASHINGTON LIFT ITS "
             "NAVAL BLOCKADE OF IRANIAN PORTS, CALLING IT COLLECTIVE "
             "PUNISHMENT OF NEARLY 90 MILLION PEOPLE.",
             None),
            ("MOSCOW",
             "RUSSIA SUMMONS ENVOYS OVER FAKE CALL",
             "BRITAIN'S AMBASSADOR CALLED THE PURPORTED MACRON-BURNHAM "
             "TRANSCRIPT A FAKE AS MOSCOW SUMMONED THE UK AND FRENCH ENVOYS; "
             "LONDON AND PARIS CALLED IT A CRUDE ATTEMPT AT DISINFORMATION.",
             None),
        ]),
        (562, [
            ("JERUSALEM",
             "EISENKOT TO FORM NEW GOVERNMENT",
             "FORMER ARMY CHIEF GADI EISENKOT SAID HE WILL PRESENT A "
             "GOVERNMENT NEXT WEEK, WITH OR WITHOUT A MAJORITY, REJECTING A "
             "LAST-MINUTE UNITY OFFER FROM BENJAMIN NETANYAHU.",
             None),
            ("MARKETS",
             "BITCOIN'S WORST DAY IN FOUR YEARS",
             "BITCOIN BROKE BELOW $50,000 FOR THE FIRST TIME SINCE AUGUST "
             "2024, FALLING MORE THAN 10% IN A DAY AS A U.S. QUANTUM WARNING "
             "SHOOK CRYPTO. HOLDERS LOCKED IN A RECORD $4 BILLION OF LOSSES.",
             "-10.8% IN A DAY"),
        ]),
        (724, [
            ("SEOUL",
             "YOON'S SENTENCE CUT TO 23 YEARS",
             "A SEOUL APPEALS COURT CUT FORMER PRESIDENT YOON SUK YEOL'S "
             "PRISON TERM FROM 30 TO 23 YEARS IN THE PYONGYANG DRONE CASE, "
             "RULING TWO CHARGES WERE A SINGLE OFFENCE.",
             None),
            (None, None, None, None),  # numbers panel, drawn below
        ]),
    ]
    for y, cells in rows:
        for i, (kicker, headline, body, accent) in enumerate(cells):
            x = 40 + i * (col_w + 40)
            if kicker is None:
                continue
            story_cell(x, y, col_w, kicker, headline, body, accent)
        vline(512, y, 140, GREY, 1)
        if y < 724:
            hline(40, y + 150, 944, GREY, 1)

    # Day-in-numbers panel (bottom-right cell).
    nx, ny = 532, 724
    rect(nx - 8, ny - 8, col_w + 16, 156, BLUE)
    rect(nx - 5, ny - 5, col_w + 10, 150, PAPER)
    draw_text("THE DAY IN NUMBERS", nx, ny + 6, 2, BLUE)
    hline(nx, ny + 28, col_w, BLUE, 1)
    numbers = [
        "BITCOIN  -10.8% IN A DAY",
        "YOON  30 TO 23 YEARS",
        "EISENKOT  47 OF 120 SEATS",
        "GONZALEZ  2 YEARS IN EXILE",
        "IRAN  90 MILLION PEOPLE",
    ]
    for i, line in enumerate(numbers):
        draw_text(line, nx, ny + 42 + i * 20, 2, INK)

    # Footer.
    hline(40, 900, 944, INK, 2)
    draw_centered("SOURCES: AP, REUTERS, BBC, AFP, YONHAP, XINHUA",
                  916, 1, GREY)
    draw_centered("THE WORLD TODAY | FRIDAY 4 DECEMBER 2026",
                  934, 1, INK)
    hline(40, 960, 944, INK, 3)

    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
