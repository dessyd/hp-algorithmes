#!/usr/bin/env python3
"""Génère les artefacts HP-41 à partir des listings FOCAL (hp41/*.focal) :

  - hp41/NN-slug.raw            binaire HP-41 (octets matériels, fin C0 00 0D)
  - figures/barcodes/NN-slug.png code-barres wand HP-41 (un PNG par programme)
  - annexe1-listings.tex        annexe 1 du PDF (listings FOCAL)
  - annexe2-barcodes.tex        annexe 2 du PDF (codes-barres)

Tables de référence (matériel HP-41, PAS les opcodes internes de l'émulateur) :
  - txt2raw.pl (Thomas Okken, Free42) : table complète mnemonic -> octets ;
  - FocalMaster (Compiler/OpCodes.cs, BarcodeGenerator.cs) : encodage LBL/GTO/
    XEQ, littéraux, et algorithme des lignes de code-barres ;
  - hpmuseum.org/prog/synth41.htm et surtout literature.hpcalc.org/community/
    hp41-synthetic-prog.pdf (table 2-1 « HP-41C Byte Table ») ;
  - codes-barres : prog41bar.c de LIFUTILS (réf. « Creating your own HP-41
    bar code »), cross-validé avec FocalMaster BarcodeGenerator.cs. Pipeline
    PostScript (US Letter) : prog41bar < prog.raw | barps > prog.ps.

Conventions clés :
  LBL 00-14 = 01-0F (1 octet) ; LBL 15-99 = CF nn ; LBL "s" = C0 00 F<1+n> 00 <cars>
  GTO 00-14 = B1+n 00 ; GTO 15-99 = D0 00 nn ; GTO "s" = 1D F<n> <cars> ; GTO IND nn = AE nn
  XEQ nn = E0 00 nn ; XEQ "s" = 1E F<n> <cars>
  alpha LOCAUX A-J/a-e (sans guillemets dans nos .focal, forme clavier réel,
  cf. comp41 LIFUTILS) : LBL = CF p, GTO = D0 00 p, XEQ = E0 00 p avec
  p = 0x66-0x6F (A-J) ou 0x7B-0x7F (a-e) ; avec guillemets = global
  RCL 00-15 = 20-2F ; STO 00-15 = 30-3F ; sinon RCL/STO/ST±*/ISG/DSE nn = 90/91/92/93/94/95/96/97 nn
  (IND = +0x80 ; IND X = F3) ; FIX/SCI/ENG/TONE n = 9C/9D/9E/9F n ; SF/CF/FS?C/FC?C/FS?/FC? n = A8..AD n
  littéral : chiffre d -> 1d, '.' -> 1A, 'E' -> 1B, '-' -> 1C, fin 00  (ex. 12.5 -> 11 12 1A 15 00)
  chaîne "s" = F<n> <cars> ; END = C0 00 0D ; VIEW X = 98 73 (affichage sans
  imprimante) ; PRX = A7 54 (XROM 29,20, exige l'imprimante sinon NONEXISTENT)
  ; X>=Y? et X>=0? N'EXISTENT PAS sur HP-41 : A2 est un préfixe XROM
  ; (A0-A7 = fonctions périphériques, cf. hp41-synthetic-prog.pdf) — utiliser
  ; X>Y?/X=Y? en double test, X<=0? ou X<=Y? avec opérandes inversés

Code-barres (FocalMaster BarcodeGenerator.cs) : lignes de 13 octets de données
+ en-tête 3 octets [checksum, 0x10|numéro%16, (trailing<<4)|leading] ; checksum =
somme end-around-carry (mod 255) de toute la ligne ; barres : 00 + 8 bits/octet
(MSB d'abord, 1=large=2x étroite, 0=étroite) + 10 ; gap = 1 étroite après chaque barre.
"""
import re
import struct
import sys
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HP41 = REPO / "hp41"
ALGO = REPO / "algorithmes"
BARCODES = REPO / "figures" / "barcodes"

# ── Table des opcodes HP-41 (octets matériels) ────────────────────────────────
SINGLE = {
    "+": 0x40, "-": 0x41, "−": 0x41, "*": 0x42, "×": 0x42, "/": 0x43, "÷": 0x43,
    "X<Y?": 0x44, "X>Y?": 0x45, "X<=Y?": 0x46, "Σ+": 0x47, "Σ-": 0x48,
    "HMS+": 0x49, "HMS-": 0x4A, "MOD": 0x4B, "%": 0x4C, "%CH": 0x4D,
    "P-R": 0x4E, "R-P": 0x4F, "->R": 0x4E, "->P": 0x4F, "->DEG": 0x6B, "->RAD": 0x6A,
    "LN": 0x50, "X^2": 0x51, "X²": 0x51, "SQRT": 0x52,
    "Y^X": 0x53, "CHS": 0x54, "E^X": 0x55, "LOG": 0x56, "10^X": 0x57,
    "E^X-1": 0x58, "SIN": 0x59, "COS": 0x5A, "TAN": 0x5B, "ASIN": 0x5C,
    "ACOS": 0x5D, "ATAN": 0x5E, "DEC": 0x5F, "1/X": 0x60, "ABS": 0x61,
    "FACT": 0x62, "X#0?": 0x63, "X>0?": 0x64, "LN1+X": 0x65, "X<0?": 0x66,
    "X=0?": 0x67, "INT": 0x68, "FRAC": 0x69, "FRC": 0x69, "D-R": 0x6A,
    "R-D": 0x6B, "->HMS": 0x6C, "HMS": 0x6C, "HR": 0x6D, "->HR": 0x6D,
    "RND": 0x6E, "OCT": 0x6F, "CLΣ": 0x70, "X<>Y": 0x71, "PI": 0x72,
    "CLST": 0x73, "R^": 0x74, "RDN": 0x75, "LASTX": 0x76, "CLX": 0x77,
    "X=Y?": 0x78, "X#Y?": 0x79, "SIGN": 0x7A, "X<=0?": 0x7B, "MEAN": 0x7C,
    "SDEV": 0x7D, "AVIEW": 0x7E, "CLD": 0x7F, "DEG": 0x80, "RAD": 0x81,
    "GRAD": 0x82, "ENTER": 0x83, "STOP": 0x84, "RTN": 0x85, "BEEP": 0x86,
    "CLA": 0x87, "ASHF": 0x88, "PSE": 0x89, "CLRG": 0x8A, "CLREG": 0x8A,
    "AOFF": 0x8B, "AON": 0x8C, "OFF": 0x8D, "PROMPT": 0x8E, "ADV": 0x8F,
}
TWO_BYTE = {  # préfixe + numéro de registre (00-99)
    "RCL": 0x90, "STO": 0x91, "ST+": 0x92, "ST-": 0x93, "ST*": 0x94,
    "ST/": 0x95, "ISG": 0x96, "DSE": 0x97, "VIEW": 0x98, "ASTO": 0x9A, "ARCL": 0x9B,
}
SHORT_REG = {"RCL": 0x20, "STO": 0x30}          # registres 00-15 en 1 octet
FMT = {"FIX": 0x9C, "SCI": 0x9D, "ENG": 0x9E, "TONE": 0x9F}
FLAGS = {"SF": 0xA8, "CF": 0xA9, "FS?C": 0xAA, "FC?C": 0xAB, "FS?": 0xAC, "FC?": 0xAD}
PRX = (0xA7, 0x54)                              # XROM 29,20
END = (0xC0, 0x00, 0x0D)
STACK_CODE = {"T": 0x70, "Z": 0x71, "Y": 0x72, "X": 0x73, "L": 0x74}
# Labels alpha LOCAUX (forme clavier réel, cf. comp41 LIFUTILS) : A-J -> 0x66-0x6F,
# a-e -> 0x7B-0x7F. Dans nos .focal : sans guillemets (LBL E) = local,
# avec guillemets (LBL "E") = global.
LOCAL_ALPHA = {chr(ord("A") + i): 0x66 + i for i in range(10)}
LOCAL_ALPHA.update({chr(ord("a") + i): 0x7B + i for i in range(5)})


def hp41_char(c: str) -> int:
    """Code caractère HP-41 (ASCII pour les caractères courants)."""
    special = {"@": 13, "#": 29, "£": 30, "π": 123, "→": 125, "&": 126}
    return special.get(c, ord(c))


def encode_number(text: str) -> bytes:
    """Littéral numérique -> octets (chiffre d -> 1d, . -> 1A, E -> 1B, - -> 1C, fin 00)."""
    out = bytearray()
    for ch in text:
        if ch.isdigit():
            out.append(0x10 + int(ch))
        elif ch == ".":
            out.append(0x1A)
        elif ch in "Ee":
            out.append(0x1B)
        elif ch == "-":
            out.append(0x1C)
        else:
            raise ValueError(f"caractère non numérique: {ch!r} dans {text!r}")
    out.append(0x00)
    return bytes(out)


def encode_alpha_string(s: str) -> bytes:
    if len(s) > 15:
        raise ValueError(f"chaîne > 15 caractères (à découper): {s!r}")
    return bytes([0xF0 + len(s)]) + bytes(hp41_char(c) for c in s)


def encode_stmt(instr: str) -> bytes:
    instr = instr.strip()
    if not instr:
        return b""
    # chaîne alpha "..."
    m = re.match(r'^"([^"]*)"$', instr)
    if m:
        return encode_alpha_string(m.group(1))
    # littéral numérique (avec EEX éventuel)
    m = re.match(r'^(-?\d+(?:\.\d+)?)(?:\s+EEX\s+(-?\d+))?$', instr)
    if m:
        text = m.group(1) + ("E" + m.group(2) if m.group(2) else "")
        return encode_number(text)
    m = re.match(r'^EEX\s+(-?\d+)$', instr)
    if m:
        return encode_number("E" + m.group(1))
    # LBL/GTO/XEQ alpha LOCAL (A-J, a-e sans guillemets — forme clavier réel)
    m = re.match(r'^(LBL|GTO|XEQ)\s+([A-Ja-e])$', instr)
    if m:
        kind, p = m.group(1), LOCAL_ALPHA[m.group(2)]
        if kind == "LBL":
            return bytes([0xCF, p])
        if kind == "GTO":
            return bytes([0xD0, 0x00, p])
        return bytes([0xE0, 0x00, p])                          # XEQ local
    # LBL/GTO/XEQ alpha global (avec guillemets)
    m = re.match(r'^(LBL|GTO|XEQ)\s+"([^"]+)"$', instr)
    if m:
        kind, name = m.group(1), m.group(2)
        chars = bytes(hp41_char(c) for c in name)
        if kind == "LBL":   # C0 00 F<1+n> 00 <cars>  (longueur inclut l'octet d'assignation de touche)
            return bytes([0xC0, 0x00, 0xF1 + len(chars), 0x00]) + chars
        if kind == "GTO":   # 1D F<n> <cars>
            return bytes([0x1D, 0xF0 + len(chars)]) + chars
        return bytes([0x1E, 0xF0 + len(chars)]) + chars        # XEQ "s"
    # LBL/GTO/XEQ numérique
    m = re.match(r'^(LBL|GTO|XEQ)\s+(\d+)$', instr)
    if m:
        kind, n = m.group(1), int(m.group(2))
        if kind == "LBL":
            return bytes([0x01 + n]) if n <= 14 else bytes([0xCF, n])
        if kind == "GTO":
            return bytes([0xB1 + n, 0x00]) if n <= 14 else bytes([0xD0, 0x00, n])
        return bytes([0xE0, 0x00, n])                          # XEQ nn
    # GTO IND nn
    m = re.match(r'^GTO\s+IND\s+(\d+)$', instr)
    if m:
        return bytes([0xAE, int(m.group(1))])
    # STO/RCL/ST±*/ISG/DSE [IND] nn ou [IND] stack
    m = re.match(r'^(STO|RCL|ST\+|ST-|ST\*|ST/|ISG|DSE|VIEW|ASTO|ARCL)\s+(IND\s+)?(X|Y|Z|T|L|\d+)$', instr)
    if m:
        op, ind, arg = m.group(1), m.group(2), m.group(3)
        prefix = TWO_BYTE[op]
        if arg in STACK_CODE:
            second = STACK_CODE[arg] | (0x80 if ind else 0)
        else:
            second = int(arg) | (0x80 if ind else 0)
            if not ind and op in SHORT_REG and int(arg) <= 15:
                return bytes([SHORT_REG[op] + int(arg)])
        return bytes([prefix, second])
    # FIX/SCI/ENG/TONE n
    m = re.match(r'^(FIX|SCI|ENG|TONE)\s+(\d+)$', instr)
    if m:
        return bytes([FMT[m.group(1)], int(m.group(2))])
    # SF/CF/FS?/FC?/FS?C/FC?C n
    m = re.match(r'^(FS\?C|FC\?C|FS\?|FC\?|SF|CF)\s+(\d+)$', instr)
    if m:
        return bytes([FLAGS[m.group(1)], int(m.group(2))])
    # PRX (XROM 29,20)
    if instr == "PRX":
        return bytes(PRX)
    if instr in ("X>=Y?", "X>=0?"):
        raise ValueError(f"{instr!r} n'existe pas sur HP-41 (A2 = préfixe XROM) : "
                         "utiliser X>Y?/X=Y? en double test, X<=0? ou X<=Y?")
    if instr == "END":
        return bytes(END)
    if instr in SINGLE:
        return bytes([SINGLE[instr]])
    raise ValueError(f"instruction non encodable: {instr!r}")


def split_statements(body: str):
    """Découpe le corps d'une ligne FOCAL en instructions (nombre + suite)."""
    stmts = []
    rest = body.strip()
    while rest:
        if rest.startswith('"'):
            m = re.match(r'^"([^"]*)"', rest)
            s = m.group(1)
            for i in range(0, len(s), 15):   # chaînes HP-41 : 15 cars max par segment F
                stmts.append('"' + s[i:i + 15] + '"')
            rest = rest[m.end():].strip()
            continue
        m = re.match(r'^-?\d+(?:\.\d+)?(?:\s+EEX\s+-?\d+)?(?=\s|$)', rest)
        if m:
            stmts.append(m.group(0))
            rest = rest[m.end():].strip()
            continue
        m = re.match(r'^EEX\s+-?\d+', rest)
        if m:
            stmts.append(m.group(0))
            rest = rest[m.end():].strip()
            continue
        # mnémonique le plus long d'abord
        for mn in sorted(set(SINGLE) | set(TWO_BYTE) | set(FMT) | set(FLAGS) | {"END", "PRX"},
                         key=len, reverse=True):
            if rest == mn or rest.startswith(mn + " ") or rest.startswith(mn + "\t"):
                # consommer le mnémonique + son paramètre éventuel
                m2 = re.match(re.escape(mn) + r'(?:\s+("[^"]*"|IND\s+\w+|[XYZTL]|\d+))?', rest)
                stmts.append(m2.group(0).strip())
                rest = rest[m2.end():].strip()
                break
        else:
            m = re.match(r'^(LBL|GTO|XEQ)\s+("[^"]*"|IND\s+\d+|\d+|[A-Ja-e](?=\s|$))', rest)
            if m:
                stmts.append(m.group(0).strip())
                rest = rest[m.end():].strip()
                continue
            raise ValueError(f"instruction non reconnue: {rest!r}")
    return stmts


def parse_focal(path: Path):
    """Retourne la liste des statements (bytes) du listing FOCAL, END inclus."""
    statements = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("%%"):
            continue
        m = re.match(r"^(\d+)\s+(.*)$", s)
        if not m:
            raise ValueError(f"{path.name}: ligne sans numéro: {line!r}")
        body = m.group(2)
        if body.lstrip().startswith("%"):
            continue
        # commentaire ';' hors chaînes
        in_str = False
        cut = len(body)
        for i, ch in enumerate(body):
            if ch == '"':
                in_str = not in_str
            elif ch == ";" and not in_str:
                cut = i
                break
        body = body[:cut].strip()
        if not body:
            continue
        for st in split_statements(body):
            statements.append(encode_stmt(st))
    return statements


# ── Décodeur (auto-vérification : decode(encode(x)) == x) ─────────────────────
def decode(raw: bytes):
    stmts = []
    i = 0
    n = len(raw)
    while i < n:
        b = raw[i]
        if raw[i:i + 3] == bytes(END):
            stmts.append(bytes(END))
            i += 3
            continue
        if b == 0xC0 and i + 2 < n and 0xF0 <= raw[i + 2] <= 0xFF:  # LBL "s"
            ln = raw[i + 2] & 0x0F
            stmts.append(raw[i:i + 3 + ln])
            i += 3 + ln
            continue
        if b in (0x1D, 0x1E):                                          # GTO/XEQ "s"
            ln = raw[i + 1] & 0x0F
            stmts.append(raw[i:i + 2 + ln])
            i += 2 + ln
            continue
        if b == 0xF0 or (0xF0 <= b <= 0xFF):                           # chaîne "s"
            ln = b & 0x0F
            stmts.append(raw[i:i + 1 + ln])
            i += 1 + ln
            continue
        if 0x01 <= b <= 0x0F:                                          # LBL 00-14
            stmts.append(bytes([b]))
            i += 1
            continue
        if b == 0xCF:                                                  # LBL 15-99
            stmts.append(raw[i:i + 2])
            i += 2
            continue
        if 0xB1 <= b <= 0xBF:                                         # GTO 00-14
            stmts.append(raw[i:i + 2])
            i += 2
            continue
        if b in (0xD0, 0xE0):                                          # GTO/XEQ 15-99
            stmts.append(raw[i:i + 3])
            i += 3
            continue
        if b == 0xAE:                                                 # GTO IND nn
            stmts.append(raw[i:i + 2])
            i += 2
            continue
        if b in (0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F,
                 0x30, 0x31, 0x32, 0x33, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F):
            stmts.append(bytes([b]))                                  # RCL/STO 00-15
            i += 1
            continue
        if b in tuple(TWO_BYTE.values()) or b in tuple(FMT.values()) or b in tuple(FLAGS.values()) \
           or b == 0xA7:
            stmts.append(raw[i:i + 2])
            i += 2
            continue
        if 0x10 <= b <= 0x1C:                                         # littéral numérique
            j = i
            while j < n and 0x10 <= raw[j] <= 0x1C:   # terminé par un non-chiffre
                j += 1
            if j < n and raw[j] == 0x00:             # ou par un 00 explicite
                j += 1
            stmts.append(raw[i:j])
            i = j
            continue
        stmts.append(bytes([b]))                                       # op 1 octet
        i += 1
    return stmts


# ── Codes-barres (algorithme LIFUTILS prog41bar.c) ────────────────────────────
MAX_CODE_BYTES = 13  # octets de données par ligne (16 - 3 d'en-tête)


def _add_checksum(c: int, b: int) -> int:
    c += b
    if c > 255:
        c += 1          # report end-around (mod 255), comme prog41bar
    return c & 255


def _inst_length(mem: bytes, pc: int) -> int:
    """Longueur de l'instruction en pc, règle identique à inst_length() de
    prog41bar (LIFUTILS) : par quartet haut, littéraux = octets 0x10-0x1C
    comptés un par un (le terminateur 00 est un NULL à part)."""
    b = mem[pc]
    hi = b >> 4
    if hi in (0, 2, 3, 4, 5, 6, 7, 8):
        return 1
    if hi == 1:
        if b > 0x1C:                       # GTO/XEQ alpha : 1D/1E F<len>
            return (mem[pc + 1] & 0x0F) + 2
        n = 0                              # littéral numérique : octets 10-1C
        while pc + n < len(mem) and 0x0F < mem[pc + n] < 0x1D:
            n += 1
        return max(n, 1)
    if hi in (9, 0xA, 0xB):
        return 2
    if hi == 0xC:
        if (b & 0x0E) == 0x0E:             # CE/CF : échanges et LBL 15-99
            return 2
        if mem[pc + 2] & 0x80:              # label global : C0-CD .. F<len> ..
            return (mem[pc + 2] & 0x0F) + 3
        return 3                           # END
    if hi in (0xD, 0xE):
        return 3
    return (b & 0x0F) + 1                  # hi == 0xF : chaîne texte


def barcode_rows(raw: bytes):
    """Lignes de code-barres, identiques à prog41bar (LIFUTILS, réf.
    "Creating your own HP-41 bar code") : [checksum_cumul, 0x10|num%16,
    (n_start<<4)|n_end, données...], 13 octets de données max par ligne,
    END patché en C0 00 2F (GTO non compilés)."""
    mem = bytearray(raw)
    if mem[-3:] == b"\xc0\x00\x0d":         # END -> C0 00 2F dans le code-barres
        mem[-1] = 0x2F
    rows = []
    checksum = 0
    pc = 0
    row = 0
    space_left = MAX_CODE_BYTES
    inst_left = 0
    n_start = 0
    start_pc = 0
    total = len(mem)

    def emit(r, n_s, n_e, data):
        nonlocal checksum
        type_byte = 0x10 + (r & 0xF)
        overflow = ((n_s & 0xF) << 4) + (n_e & 0xF)
        checksum = _add_checksum(checksum, type_byte)
        checksum = _add_checksum(checksum, overflow)
        for b in data:
            checksum = _add_checksum(checksum, b)
        rows.append(bytes([checksum, type_byte, overflow]) + bytes(data))

    while pc < total:
        if space_left == MAX_CODE_BYTES:
            n_start = min(MAX_CODE_BYTES, inst_left)
            start_pc = pc
        if not inst_left:
            inst_left = _inst_length(mem, pc)
        bytes_fit = min(space_left, inst_left)
        pc += bytes_fit
        space_left -= bytes_fit
        inst_left -= bytes_fit
        if not space_left:
            n_end = bytes_fit if inst_left else 0
            emit(row, n_start, n_end, mem[start_pc:start_pc + MAX_CODE_BYTES])
            row += 1
            space_left = MAX_CODE_BYTES
    if space_left != MAX_CODE_BYTES:
        emit(row, n_start, 0, mem[start_pc:start_pc + MAX_CODE_BYTES - space_left])
    return rows


def bits_of_row(row: bytes):
    bits = [0, 0]
    for b in row:
        for j in range(7, -1, -1):
            bits.append((b >> j) & 1)
    bits += [1, 0]
    return bits


def write_png(path: Path, width: int, height: int, pixels: bytearray):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + bytes(pixels[y * width:(y + 1) * width]) for y in range(height))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


# Dimensions en unités (1 unité = SCALE px). Barre large = 2 × étroite,
# espace = 1 étroite (ratio 1:2 conforme au manuel 82153-90019). Barres
# deux fois plus larges que la version précédente et plus d'espace entre
# deux lignes, pour une lecture au wand facilitée.
NARROW, GAP, WIDE, SCALE = 6, 6, 12, 4
BAR_H = 80        # hauteur d'une ligne de barres, en unités (x2 pour le wand)
ROW_GAP = 24      # espace entre deux lignes, en unités
MARGIN = 6        # marge horizontale, en unités
TEXT_WIDTH_MM = 160.0   # largeur d'impression de la plus longue ligne (mm)


def row_units(bits) -> int:
    return sum((WIDE if b else NARROW) + GAP for b in bits)


def render_barcode_png(path: Path, rows):
    """Rend le PNG du code-barres ; renvoie la largeur (en unités) de la
    plus longue ligne, pour calculer la largeur d'impression."""
    all_bits = [bits_of_row(r) for r in rows]
    max_units = max(row_units(b) for b in all_bits)
    width = (2 * MARGIN + max_units) * SCALE
    height = len(rows) * BAR_H * SCALE + (len(rows) - 1) * ROW_GAP * SCALE + ROW_GAP * SCALE
    px = bytearray(b"\xff" * (width * height))   # blanc
    y = (ROW_GAP // 2) * SCALE
    for bits in all_bits:
        x = MARGIN * SCALE
        for b in bits:
            w = (WIDE if b else NARROW) * SCALE
            for yy in range(y, y + BAR_H * SCALE):
                base = yy * width + x
                px[base:base + w] = b"\x00" * w
            x += w + GAP * SCALE
        y += (BAR_H + ROW_GAP) * SCALE
    write_png(path, width, height, px)
    return max_units


# ── Annexes LaTeX ─────────────────────────────────────────────────────────────
LABEL_RE = re.compile(r'^\s*\d+\s+LBL "([^"]+)"', re.M)

LST_DIR = REPO / "figures" / "listings"

# Translittération pour l'annexe 1 : les symboles non ASCII absents de la
# police mono TeX sont remplacés par des maths $...$ (style listings mathescape).
LST_MAP = {
    "π": "$\\pi$", "α": "$\\alpha$", "β": "$\\beta$", "γ": "$\\gamma$", "δ": "$\\delta$",
    "ε": "$\\varepsilon$", "θ": "$\\theta$", "λ": "$\\lambda$", "μ": "$\\mu$",
    "σ": "$\\sigma$", "τ": "$\\tau$", "φ": "$\\varphi$", "Δ": "$\\Delta$", "Σ": "$\\Sigma$",
    "×": "$\\times$", "÷": "$\\div$", "·": "$\\cdot$", "≠": "$\\neq$", "≤": "$\\leq$",
    "≥": "$\\geq$", "≈": "$\\approx$", "∫": "$\\int$", "√": "$\\surd$",
    "⇔": "$\\Leftrightarrow$", "→": "$\\rightarrow$", "←": "$\\leftarrow$",
    "½": "$\\frac{1}{2}$", "⁴": "$^{4}$", "°": "$^{\\circ}$", "±": "$\\pm$",
    "—": "---", "«": "<<", "»": ">>",
}


def transliterate(text: str) -> str:
    return "".join(LST_MAP.get(c, c) for c in text)


def chapter_title(slug: str) -> str:
    tex = ALGO / f"{slug}.tex"
    text = tex.read_text(encoding="utf-8")
    m = re.search(r"\\begin\{algorithme\}(?:\[[^\]]*\])?\{", text)
    if not m:
        return slug
    # extraction à accolades équilibrées du titre
    i = m.end()
    depth = 1
    out = []
    while i < len(text) and depth:
        ch = text[i]
        if ch == "{":
            depth += 1
            if depth > 1:
                out.append(ch)
        elif ch == "}":
            depth -= 1
            if depth:
                out.append(ch)
        else:
            out.append(ch)
        i += 1
    title = "".join(out)
    # aplati pour un titre de section : texorpdfstring -> forme PDF, espaces normalisés
    title = re.sub(r"\\texorpdfstring\{([^{}]*)\}\{([^{}]*)\}", r"\2", title)
    title = re.sub(r"\\[a-zA-Z]+\s*", " ", title)
    title = title.replace("{", "").replace("}", "")
    return " ".join(title.split())


def main():
    BARCODES.mkdir(parents=True, exist_ok=True)
    LST_DIR.mkdir(parents=True, exist_ok=True)
    focals = sorted(HP41.glob("*.focal"))
    if not focals:
        sys.exit("aucun fichier hp41/*.focal trouvé")
    annexe1 = ["% Généré par scripts/hp41_artifacts.py — ne pas éditer à la main.\n"]
    annexe2 = ["% Généré par scripts/hp41_artifacts.py — ne pas éditer à la main.\n"]
    prepared = []
    for focal in focals:
        slug = focal.stem
        # copie translittérée pour l'annexe 1 (symboles -> $...$, mathescape)
        (LST_DIR / f"{slug}.lst").write_text(transliterate(focal.read_text(encoding="utf-8")), encoding="utf-8")
        statements = parse_focal(focal)
        if not statements or statements[-1] != bytes(END):
            statements.append(bytes(END))   # comme prog41bar : END toujours présent
        # Optimisation « sans NOP » (comp41 de dessyd/lifutils) : le 0x00 de fin
        # d'un littéral numérique est inutile si l'octet suivant n'est pas un
        # chiffre (0x10-0x1C) — le CPU termine le nombre au premier non-chiffre.
        # On ne le garde que devant un autre littéral numérique.
        optimized = []
        for k, st in enumerate(statements):
            if st and 0x10 <= st[0] <= 0x1C and st[-1] == 0x00:
                nxt = statements[k + 1] if k + 1 < len(statements) else b""
                if not nxt or not (0x10 <= nxt[0] <= 0x1C):
                    st = st[:-1]
            optimized.append(st)
        statements = optimized
        raw = b"".join(statements)
        # auto-vérification : le décodage doit redonner les mêmes instructions
        back = decode(raw)
        assert back == statements, f"{slug}: écart encode/décode\n{statements}\n{back}"
        (HP41 / f"{slug}.raw").write_bytes(raw)
        prepared.append((focal, slug, raw, barcode_rows(raw), len(statements)))
    # échelle d'impression uniforme pour tous les codes-barres : la plus longue
    # ligne de tous les programmes occupe TEXT_WIDTH_MM (barres idem partout)
    global_max = max(max(row_units(bits_of_row(r)) for r in rows)
                     for (_, _, _, rows, _) in prepared)
    unit_mm = TEXT_WIDTH_MM / (2 * MARGIN + global_max)
    for focal, slug, raw, rows, n_stmt in prepared:
        max_units = render_barcode_png(BARCODES / f"{slug}.png", rows)
        width_mm = (2 * MARGIN + max_units) * unit_mm
        title = chapter_title(slug)
        label = LABEL_RE.search(focal.read_text(encoding="utf-8")).group(1)
        num = slug.split("-")[0]
        annexe1.append(
            f"\\clearpage\n"
            f"\\subsection*{{{num} - {label} \\textbf{{{title}}}}}\n"
            f"\\lstinputlisting[style=focal]{{figures/listings/{slug}.lst}}\n\n"
        )
        annexe2.append(
            f"\\clearpage\n"
            f"\\subsection*{{{num} - {label} \\textbf{{{title}}}}}\n"
            f"\\noindent\\includegraphics[width={width_mm:.1f}mm, height=0.90\\textheight, keepaspectratio]"
            f"{{figures/barcodes/{slug}.png}}\n\n"
        )
        print(f"{slug}: {n_stmt} instructions, {len(raw)} octets, "
              f"{len(rows)} ligne(s) de code-barres, label {label}, "
              f"largeur imprimée {width_mm:.1f} mm")
    (REPO / "annexe1-listings.tex").write_text("".join(annexe1), encoding="utf-8")
    (REPO / "annexe2-barcodes.tex").write_text("".join(annexe2), encoding="utf-8")
    print(f"OK : {len(focals)} programmes -> .raw + codes-barres + annexes "
          f"(1 unité = {unit_mm:.4f} mm, barre étroite = {NARROW * unit_mm:.3f} mm)")


if __name__ == "__main__":
    main()
