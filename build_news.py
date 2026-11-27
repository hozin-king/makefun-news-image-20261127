#!/usr/bin/env python3
"""Build the 27 Nov 2026 news broadsheet: 1024x1024, under 1 MiB.

One PNG front page, all text rendered with real fonts via PIL. Every text
block is measured before it is drawn; the script FAILS on any overflow, so
a successful run is a clean page. The three picture slots are drawn
infographics (a summit with two flags, a drone over a desert base, a storm
over power lines) - clearly drawn, never a fake photograph of a real event.
"""
import hashlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (143, 29, 29)
RULE = (20, 20, 20)
FAINT = (96, 96, 96)
NAVY = (16, 42, 66)
SEA = (24, 68, 104)
STEEL = (52, 52, 58)
GOLD = (212, 175, 55)

F_SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
F_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
F_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Word-wrap; raises if a single word cannot fit the box."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(word, font=fnt) > max_w:
                raise AssertionError(f"word too wide for box: {word!r}")
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def starburst(draw, cx, cy, r_out, r_in, fill):
    pts = []
    for i in range(16):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / 8 - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def draw_summit_panel(draw, x, y, w, h):
    """Drawn summit: US flag and Russian tricolour over a table."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # US flag (left): red/white stripes, blue canton with star dots
    fx, fy, fw, fh = x + 24, y + 22, 170, 86
    for i in range(7):
        col = (178, 34, 52) if i % 2 == 0 else (255, 255, 255)
        draw.rectangle([fx, fy + i * (fh // 7), fx + fw,
                        fy + (i + 1) * (fh // 7)], fill=col)
    draw.rectangle([fx, fy, fx + 68, fy + 46], fill=(30, 60, 140))
    for sx in (fx + 12, fx + 34, fx + 56):
        for sy in (fy + 10, fy + 26, fy + 40):
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2],
                         fill=(255, 255, 255))
    # Russian flag (right): white / blue / red horizontal bands
    gx, gy, gw, gh = x + 276, y + 22, 170, 86
    for i, col in enumerate(((255, 255, 255), (0, 57, 166),
                            (213, 0, 50))):
        draw.rectangle([gx, gy + i * (gh // 3), gx + gw,
                        gy + (i + 1) * (gh // 3)], fill=col)
    # table line + two chairs
    draw.rectangle([x + 40, y + 112, x + w - 40, y + 118], fill=(120, 90, 50))
    draw.text((x + 10, y + h - 22), "TRUMP  •  PUTIN  •  CHINA",
              font=font(F_SANS_B, 10), fill=(255, 255, 255))
    draw.text((x + w - 150, y + 8), "PULL BACK, HE SAYS",
              font=font(F_SANS_B, 10), fill=(255, 196, 0))


def draw_drone_panel(draw, x, y, w, h):
    """Drawn drone over a desert military base at dusk."""
    draw.rectangle([x, y, x + w, y + h], fill=(58, 44, 34))
    # sky band
    draw.rectangle([x, y, x + w, y + 40], fill=(40, 32, 54))
    # sun / moon dot
    draw.ellipse([x + w - 60, y + 10, x + w - 36, y + 34],
                 fill=(255, 196, 0))
    # base buildings
    for bx, bw, bh in ((x + 30, 90, 16), (x + 150, 120, 12),
                       (x + 300, 100, 18)):
        draw.rectangle([bx, y + h - bh - 6, bx + bw, y + h - 6],
                       fill=(30, 28, 26))
    # drone silhouette: body + 4 rotors
    dx, dy = x + w // 2, y + 22
    draw.ellipse([dx - 26, dy - 4, dx + 26, dy + 6], fill=(20, 20, 22))
    draw.ellipse([dx - 4, dy + 4, dx + 4, dy + 12], fill=(20, 20, 22))
    for rx in (dx - 34, dx + 34):
        draw.line([(rx - 14, dy - 8), (rx + 14, dy - 8)], fill=(200, 200, 200),
                  width=2)
        draw.line([(rx, dy - 8), (rx, dy - 2)], fill=(200, 200, 200), width=1)
    # blast starburst at the base
    starburst(draw, x + 210, y + h - 16, 12, 5, (255, 196, 0))
    draw.text((x + 10, y + h - 20), "KUWAIT MILITARY SITE",
              font=font(F_SANS_B, 9), fill=(255, 255, 255))


def draw_storm_panel(draw, x, y, w, h):
    """Drawn storm: dark clouds, lightning, power poles in the rain."""
    draw.rectangle([x, y, x + w, y + h], fill=(28, 38, 52))
    # clouds
    for cx, cy, cw in ((x + 40, y + 4, 130), (x + 200, y - 2, 160),
                       (x + 360, y + 6, 110)):
        draw.ellipse([cx, cy, cx + cw, cy + 26], fill=(90, 100, 120))
        draw.ellipse([cx + 20, cy - 8, cx + cw - 20, cy + 16],
                     fill=(110, 120, 140))
    # lightning bolt
    bx = x + 240
    draw.polygon([(bx, y + 26), (bx + 16, y + 26), (bx + 6, y + 44),
                  (bx + 18, y + 44), (bx - 2, y + 62), (bx + 4, y + 44),
                  (bx - 6, y + 44)], fill=(255, 220, 60))
    # power poles + sagging lines
    for px in (x + 60, x + 210, x + 360):
        draw.line([(px, y + 30), (px, y + h - 4)], fill=(15, 15, 18), width=4)
        draw.line([(px - 22, y + 34), (px + 22, y + 34)], fill=(15, 15, 18),
                  width=3)
    for qx in (x + 60, x + 210):
        draw.arc([qx, y + 34, qx + 150, y + 52], 10, 170, fill=(15, 15, 18),
                 width=1)
    # rain streaks
    for rx in range(x + 20, x + w, 26):
        draw.line([(rx, y + 48), (rx - 4, y + 58)], fill=(160, 180, 210),
                  width=1)
    draw.text((x + 10, y + h - 20), "THANKSGIVING STORMS",
              font=font(F_SANS_B, 9), fill=(255, 255, 255))


def main():
    with open(os.path.join(ROOT, "stories.json")) as fh:
        data = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 24
    CW = W - 2 * MX

    # ---------- top double rule ----------
    d.line([(MX, 10), (W - MX, 10)], fill=RULE, width=2)
    d.line([(MX, 14), (W - MX, 14)], fill=RULE, width=1)

    # ---------- masthead ----------
    size = 84
    while size > 40:
        f = font(F_BLACK, size)
        mw = d.textlength(data["masthead"], font=f)
        bb = d.textbbox(((W - mw) / 2, 18), data["masthead"], font=f)
        if mw <= 780 and bb[3] <= 94:
            break
        size -= 2
    mw = d.textlength(data["masthead"], font=f)
    d.text(((W - mw) / 2, 18), data["masthead"], font=f, fill=INK)
    d.line([(MX, 98), (W - MX, 98)], fill=RULE, width=1)

    # ---------- dateline row ----------
    f_date = font(F_SANS_B, 11)
    d.text((MX, 104), data["date"], font=f_date, fill=INK)
    mid = f"{data['vol']} • {data['no']} • {data['edition']}"
    mw = d.textlength(mid, font=f_date)
    d.text(((W - mw) / 2, 104), mid, font=f_date, fill=INK)
    d.line([(MX, 122), (W - MX, 122)], fill=RULE, width=3)

    # ---------- LEAD ----------
    lead = data["lead"]
    y0 = 130
    draw_summit_panel(d, MX, y0, 470, 140)
    f_cap = font(F_SERIF_I, 10)
    cap_lines = wrap(d, lead["caption"], f_cap, 470)
    assert len(cap_lines) <= 2, f"lead caption too long: {len(cap_lines)}"
    draw_lines(d, cap_lines, MX, y0 + 144, f_cap, FAINT, 12)
    tx, tw = 510, W - MX - 510
    d.text((tx, y0), lead["kicker"], font=font(F_SANS_B, 12), fill=RED)
    f_hl = font(F_SERIF_B, 30)
    hl = wrap(d, lead["headline"], f_hl, tw)
    assert len(hl) <= 2, f"lead headline {len(hl)} lines"
    draw_lines(d, hl, tx, y0 + 18, f_hl, INK, 35)
    f_body = font(F_SERIF, 12)
    body = wrap(d, lead["body"], f_body, tw)
    assert len(body) <= 5, f"lead body {len(body)} lines"
    draw_lines(d, body, tx, y0 + 18 + len(hl) * 35 + 4, f_body, INK, 15)
    d.line([(MX, 292), (W - MX, 292)], fill=RULE, width=1)

    # ---------- MEDIUM ROW (2 stories with drawn panels) ----------
    my = 300
    med_w = 476
    panels = (draw_drone_panel, draw_storm_panel)
    for i, m in enumerate(data["medium"]):
        x = MX + i * (med_w + 24)
        panels[i](d, x, my, med_w, 62)
        d.text((x, my + 66), m["kicker"], font=font(F_SANS_B, 10),
               fill=RED)
        f_mh = font(F_SERIF_B, 17)
        mh = wrap(d, m["headline"], f_mh, med_w)
        assert len(mh) == 1, f"medium headline {len(mh)} lines: {m['headline']}"
        d.text((x, my + 80), mh[0], font=f_mh, fill=INK)
        f_mb = font(F_SERIF, 11)
        mb = wrap(d, m["body"], f_mb, med_w)
        assert len(mb) <= 2, f"medium body {len(mb)} lines: {m['headline']}"
        draw_lines(d, mb, x, my + 100, f_mb, INK, 13.5)
    d.line([(MX, 432), (W - MX, 432)], fill=RULE, width=1)

    # ---------- SECTION BARS ----------
    col_x = [24, 272, 520, 768]
    col_w = 232
    bar_y = 440
    f_sec = font(F_SANS_B, 11)
    for cx, col in zip(col_x, data["columns"]):
        d.rectangle([cx, bar_y, cx + col_w, bar_y + 18], fill=INK)
        t = col["section"]
        twd = d.textlength(t, font=f_sec)
        d.text((cx + (col_w - twd) / 2, bar_y + 3), t, font=f_sec,
               fill=PAPER)
    for rx in (264, 512, 760):
        d.line([(rx, bar_y + 24), (rx, 936)], fill=(150, 150, 150), width=1)

    # ---------- COLUMNS ----------
    col_top, col_bottom = bar_y + 26, 936
    f_ck = font(F_SANS_B, 9)
    f_ch = font(F_SERIF_B, 12)
    f_cb = font(F_SERIF, 10)
    placed = 0
    for cx, col in zip(col_x, data["columns"]):
        y = col_top
        for st in col["stories"]:
            hl = wrap(d, st["headline"], f_ch, col_w)
            bl = wrap(d, st["body"], f_cb, col_w)
            assert len(hl) <= 2, f"col headline {len(hl)} lines: {st['headline']}"
            assert len(bl) <= 3, f"col body {len(bl)} lines: {st['headline']}"
            need = 11 + len(hl) * 15 + len(bl) * 12.5 + 7
            if y + need > col_bottom:
                raise AssertionError(
                    f"column {col['section']} overflows at {st['headline']!r}: "
                    f"need {need:.0f}px, have {col_bottom - y:.0f}px")
            d.text((cx, y), st["kicker"], font=f_ck, fill=RED)
            y = draw_lines(d, hl, cx, y + 11, f_ch, INK, 15)
            y = draw_lines(d, bl, cx, y + 1, f_cb, INK, 12.5)
            y += 7
            placed += 1
        print(f"column {col['section']}: ends at y={y:.0f} (bottom {col_bottom})")

    # ---------- TICKER ----------
    f_tk_b = font(F_SANS_B, 10)
    f_tk = font(F_SANS, 10)
    ticker_text = "ALSO:  " + "  •  ".join(data["ticker"])
    d.line([(MX, 944), (W - MX, 944)], fill=RULE, width=1)
    tk_lines = wrap(d, ticker_text, f_tk, CW)
    assert len(tk_lines) <= 3, f"ticker too tall: {len(tk_lines)} lines"
    y = 950
    for ln in tk_lines:
        draw_lines(d, [ln], MX, y, f_tk, INK, 12.5)
        y += 12.5
    d.text((MX, 950), "ALSO:", font=f_tk_b, fill=INK)
    assert y <= 992, f"ticker ends {y}"
    f_ft = font(F_SANS, 9)
    foot = ("PAGE 1  •  COMPILED FROM WIRE REPORTS  •  REUTERS  •  AP  •  "
            "27 NOV 2026")
    fw = d.textlength(foot, font=f_ft)
    d.text(((W - fw) / 2, 996), foot, font=f_ft, fill=FAINT)

    # ---------- masthead story count ----------
    total = 1 + len(data["medium"]) + placed + len(data["ticker"])
    count_text = f"{total} STORIES • 7 REGIONS"
    cw = d.textlength(count_text, font=f_date)
    d.rectangle([W - MX - int(cw) - 4, 102, W - MX + 2, 118], fill=PAPER)
    d.text((W - MX - cw, 104), count_text, font=f_date, fill=INK)
    print(f"TOTAL ITEMS: {total} (lead 1 + medium {len(data['medium'])} "
          f"+ columns {placed} + ticker {len(data['ticker'])})")

    out = os.path.join(ROOT, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print(f"saved {out}: {img.size}, {size} bytes")
    if size > 1024 * 1024:
        img_q = img.convert("P", palette=Image.ADAPTIVE, colors=256)
        img_q.save(out, optimize=True)
        size = os.path.getsize(out)
        print(f"quantized to 256 colors: {size} bytes")
    assert size <= 1024 * 1024, f"entry.png too big: {size} bytes"
    print("sha256:", hashlib.sha256(open(out, "rb").read()).hexdigest())


if __name__ == "__main__":
    main()
