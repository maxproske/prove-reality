"""Original diagnostic typography. One playfield cell by four scanlines."""

# Each octal digit is one row of three pixels.
SMALL = {
    "0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711",
    "5": "74717", "6": "74757", "7": "71122", "8": "75757", "9": "75717",
    "A": "25755", "D": "65556", "E": "74647", "F": "74644", "G": "74557",
    "I": "72227", "L": "44447", "N": "57775", "O": "75557", "P": "75744",
    "R": "65655", "S": "74217", "T": "72222", "U": "55557", "V": "55552",
    "W": "55575", "Y": "55222", " ": "00000",
}
FIVE = [
    "#######", "#######", "##.....", "##.....", "######.", "#######",
    ".....##", ".....##", "##...##", "#######", ".#####.",
]
SEVEN = [
    "#######", "#######", ".....##", "....###", "....##.", "...###.",
    "...##..", "..###..", "..##...", "..##...", "..##...",
]
MINT, ICE, WHITE, GOLD, RED, RULE = 0xBA, 0x9C, 0x0E, 0x3C, 0x4A, 0xA4
BACKGROUND = 0xA0


def pixels(number, n):
    return [(number >> i) & 1 for i in reversed(range(n))]


def screen(page):
    rows = [[0] * 40 for _ in range(48)]
    ink = [RULE] * 48

    def put(x, y, values, colour):
        if not (0 <= x and x + len(values) <= 40 and 0 <= y < 48):
            raise ValueError("outside raster")
        rows[y][x:x + len(values)] = values
        ink[y] = colour

    def small(y, text, colour, x=None):
        if x is None:
            x = (41 - 4 * len(text)) // 2
        for i, char in enumerate(text):
            for j, digit in enumerate(SMALL[char]):
                put(x + 4 * i, y + j, pixels(int(digit), 3), colour)

    def big(x, y, art):
        for j, row in enumerate(art):
            put(x, y + j, [int(c == "#") for c in row], WHITE)

    accent = RED if page == 2 else MINT
    for y in (2, 45):
        put(3, y, [1, 1, 0] + [1] * 28 + [0, 1, 1], RULE)
    if page == 2:
        small(5, "REFUSED", accent)
        for i in range(11):
            put(13 + i, 12 + i, [1] * 3, RED)
            put(23 - i, 12 + i, [1] * 3, RED)
        small(28, "NO", WHITE)
        small(36, "PROOF", WHITE)
    else:
        small(5, "PROVED", accent, 11)
        for i, tick in enumerate((1, 3, 22, 28, 8)):
            put(4, 5 + i, pixels(tick, 5), accent)
        big(5, 12, FIVE)
        big(18, 12, FIVE)
        big(27, 12, SEVEN)
        for j in (21, 22):
            put(14, j, [1, 1], WHITE)
        if page == 0:
            for i, (left, right, colour) in enumerate(
                (("166", "24816", GOLD), ("END", "24832", ICE), ("167", "24854", MINT))
            ):
                if left == "END":
                    small(32, "E", colour, 3)
                    for j, bits in enumerate((9, 13, 15, 11, 9)):
                        put(7, 32 + j, pixels(bits, 4), colour)
                    small(32, "D", colour, 12)
                else:
                    small(25 + 7 * i, left, colour, 3)
                small(25 + 7 * i, right, colour, 18)
        else:
            small(28, "NEW", ICE)
            small(36, "PROOF", MINT)
    return rows, ink


def encode():
    """PF0 and PF2 shift low bit first. PF1 shifts high bit first."""
    tables = {name: bytearray() for name in
              ("ink", "left0", "left1", "left2", "right0", "right1", "right2")}
    for page in range(3):
        rows, ink = screen(page)
        tables["ink"].extend(ink)
        for row in rows:
            for side, bits in (("left", row[:20]), ("right", row[20:])):
                tables[side + "0"].append(sum(bits[i] << (i + 4) for i in range(4)))
                tables[side + "1"].append(sum(bits[i + 4] << (7 - i) for i in range(8)))
                tables[side + "2"].append(sum(bits[i + 12] << i for i in range(8)))
    return tables
