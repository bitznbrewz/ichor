"""Rebuild the heading tables with Python 3.15 (Unicode 17, as in Cmarkit)."""
from pathlib import Path
from unicodedata import category, unidata_version

if unidata_version != "17.0.0":
    raise SystemExit("Expected Unicode 17.0.0")

# Exclusive ends allow a single upper-bound search and a parity test.
bounds, keys, values = [], [], []
inside = False
for cp in range(0x110000):
    ch = chr(cp)
    if (category(ch)[0] in "PS") != inside:
        bounds.append(hex(cp))
        inside = not inside
    if ch.casefold() != ch.lower() or len(ch.lower()) > 1:
        keys.append(hex(cp))
        values.append(f'"{ch.casefold()}"')


def table(name, typ, entries):
    rows = ["    " + ", ".join(entries[i:i + 10]) + "," for i in range(0, len(entries), 10)]
    return f"priv const {name}: [{typ}; {len(entries)}] = [\n" + "\n".join(rows) + "\n]\n"


Path(__file__).resolve().parents[1].joinpath("src/markdown/unicode.blood").write_text(
    "// Generated from Unicode 17.0.0 by tools/unicode.py. Do not edit.\nnamespace ichor.markdown\n\n"
    + table("SYMBOL_BOUNDS", "u32", bounds) + "\n"
    + table("FOLD_KEYS", "u32", keys) + "\n"
    + table("FOLD_VALUES", "str", values),
    encoding="utf-8",
)
