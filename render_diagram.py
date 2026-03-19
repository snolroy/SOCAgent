import struct
import zlib
from pathlib import Path


WIDTH = 1800
HEIGHT = 1280
BG = (248, 250, 252)
TEXT = (15, 23, 42)
BORDER = (30, 41, 59)
MUTED = (100, 116, 139)
BLUE = (219, 234, 254)
YELLOW = (254, 249, 195)
GREEN = (220, 252, 231)
RED = (254, 226, 226)
PANEL = (241, 245, 249)
WHITE = (255, 255, 255)


FONT = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01111","10000","10000","10111","10001","10001","01111"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["11111","00100","00100","00100","00100","00100","11111"],
    "J": ["00001","00001","00001","00001","10001","10001","01110"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "Q": ["01110","10001","10001","10001","10101","10010","01101"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "W": ["10001","10001","10001","10101","10101","10101","01010"],
    "X": ["10001","10001","01010","00100","01010","10001","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    "Z": ["11111","00001","00010","00100","01000","10000","11111"],
    "0": ["01110","10001","10011","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "2": ["01110","10001","00001","00010","00100","01000","11111"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    "4": ["00010","00110","01010","10010","11111","00010","00010"],
    "5": ["11111","10000","10000","11110","00001","00001","11110"],
    "6": ["01110","10000","10000","11110","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00001","01110"],
    "-": ["00000","00000","00000","11111","00000","00000","00000"],
    ">": ["10000","01000","00100","00010","00100","01000","10000"],
    ":": ["00000","00100","00100","00000","00100","00100","00000"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    "/": ["00001","00010","00100","01000","10000","00000","00000"],
    "+": ["00000","00100","00100","11111","00100","00100","00000"],
    "(": ["00010","00100","01000","01000","01000","00100","00010"],
    ")": ["01000","00100","00010","00010","00010","00100","01000"],
    ",": ["00000","00000","00000","00000","00110","00100","01000"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}


def blank_canvas():
    return [[list(BG) for _ in range(WIDTH)] for _ in range(HEIGHT)]


def set_px(canvas, x, y, color):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        canvas[y][x] = list(color)


def fill_rect(canvas, x, y, w, h, color):
    for yy in range(max(0, y), min(HEIGHT, y + h)):
        row = canvas[yy]
        for xx in range(max(0, x), min(WIDTH, x + w)):
            row[xx] = list(color)


def draw_rect(canvas, x, y, w, h, fill, border=BORDER, thickness=3):
    fill_rect(canvas, x, y, w, h, fill)
    fill_rect(canvas, x, y, w, thickness, border)
    fill_rect(canvas, x, y + h - thickness, w, thickness, border)
    fill_rect(canvas, x, y, thickness, h, border)
    fill_rect(canvas, x + w - thickness, y, thickness, h, border)


def draw_line(canvas, x1, y1, x2, y2, color, thickness=4):
    dx = abs(x2 - x1)
    dy = -abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx + dy
    while True:
        fill_rect(canvas, x1 - thickness // 2, y1 - thickness // 2, thickness, thickness, color)
        if x1 == x2 and y1 == y2:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x1 += sx
        if e2 <= dx:
            err += dx
            y1 += sy


def draw_arrow_down(canvas, x, y1, y2, color=BORDER):
    draw_line(canvas, x, y1, x, y2, color)
    draw_line(canvas, x, y2, x - 12, y2 - 12, color)
    draw_line(canvas, x, y2, x + 12, y2 - 12, color)


def draw_arrow_right(canvas, x1, y, x2, color=BORDER):
    draw_line(canvas, x1, y, x2, y, color)
    draw_line(canvas, x2, y, x2 - 12, y - 12, color)
    draw_line(canvas, x2, y, x2 - 12, y + 12, color)


def draw_char(canvas, ch, x, y, color, scale=3):
    pattern = FONT.get(ch.upper(), FONT[" "])
    for row_idx, row in enumerate(pattern):
        for col_idx, bit in enumerate(row):
            if bit == "1":
                fill_rect(canvas, x + col_idx * scale, y + row_idx * scale, scale, scale, color)


def draw_text(canvas, text, x, y, color=TEXT, scale=3, center=False):
    lines = text.split("\n")
    char_w = 6 * scale
    char_h = 8 * scale
    for line_idx, line in enumerate(lines):
        line_width = len(line) * char_w
        start_x = x - line_width // 2 if center else x
        yy = y + line_idx * char_h
        for i, ch in enumerate(line):
            draw_char(canvas, ch, start_x + i * char_w, yy, color, scale)


def save_png(canvas, path: Path):
    raw = bytearray()
    for row in canvas:
        raw.append(0)
        for pixel in row:
            raw.extend(pixel)

    def chunk(tag, data):
        return (
            struct.pack("!I", len(data))
            + tag
            + data
            + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack("!IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    path.write_bytes(png)


def box(canvas, x, y, w, h, fill, title, subtitle=None):
    draw_rect(canvas, x, y, w, h, fill)
    draw_text(canvas, title, x + w // 2, y + 24, center=True, scale=3)
    if subtitle:
        draw_text(canvas, subtitle, x + w // 2, y + 66, color=MUTED, center=True, scale=2)


def main():
    canvas = blank_canvas()

    draw_text(canvas, "LANGGRAPH SOC WORKFLOW", WIDTH // 2, 40, scale=5, center=True)
    draw_text(canvas, "EXPLICIT ROUTING FOR CLOSE, ESCALATE, AND CONTAIN", WIDTH // 2, 95, color=MUTED, scale=2, center=True)

    box(canvas, 670, 150, 460, 90, BLUE, "RAW SIEM ALERT")
    box(canvas, 630, 290, 540, 110, WHITE, "MAIN.PY", "STARTUP CHECKS + GRAPH INVOCATION")
    box(canvas, 230, 500, 300, 110, BLUE, "PARSE_ALERT", "EXTRACT USER AND IP")
    box(canvas, 750, 500, 300, 110, BLUE, "ENRICH_ALERT", "IP, USER, AND SIEM CONTEXT")
    box(canvas, 1270, 500, 300, 110, YELLOW, "ANALYZE_ALERT", "LLM RETURNS JSON VERDICT")
    box(canvas, 750, 700, 300, 110, WHITE, "VERDICT ROUTER", "BENIGN / NEEDS_REVIEW / MALICIOUS")
    box(canvas, 130, 960, 340, 120, GREEN, "CLOSE_ALERT", "BENIGN -> CLOSE")
    box(canvas, 730, 960, 340, 120, YELLOW, "ESCALATE_ALERT", "NEEDS_REVIEW -> ESCALATE")
    box(canvas, 1330, 960, 340, 120, RED, "CONTAIN_ALERT", "MALICIOUS -> CONTAIN")

    draw_arrow_down(canvas, 900, 240, 290)
    draw_arrow_down(canvas, 900, 400, 460)
    draw_arrow_right(canvas, 530, 555, 750)
    draw_arrow_right(canvas, 1050, 555, 1270)
    draw_arrow_down(canvas, 1420, 610, 660)
    draw_line(canvas, 1420, 660, 900, 660, BORDER)
    draw_arrow_down(canvas, 900, 660, 700)
    draw_arrow_down(canvas, 900, 810, 920)
    draw_line(canvas, 900, 920, 300, 920, BORDER)
    draw_arrow_down(canvas, 300, 920, 960)
    draw_arrow_down(canvas, 900, 810, 920)
    draw_arrow_down(canvas, 900, 920, 960)
    draw_line(canvas, 900, 920, 1500, 920, BORDER)
    draw_arrow_down(canvas, 1500, 920, 960)

    draw_text(canvas, "BENIGN", 300, 885, scale=2, center=True)
    draw_text(canvas, "NEEDS_REVIEW", 900, 885, scale=2, center=True)
    draw_text(canvas, "MALICIOUS", 1500, 885, scale=2, center=True)

    out = Path(__file__).parent / "architecture_diagram_clean.png"
    save_png(canvas, out)
    print(out)


if __name__ == "__main__":
    main()
