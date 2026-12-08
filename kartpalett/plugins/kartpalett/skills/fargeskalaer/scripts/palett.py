#!/usr/bin/env python3
"""kartpalett – slå opp fargeskalaer for tematiske kart.

Kun standardbiblioteket; kjør med `uv run palett.py ...` eller `python3 palett.py ...`.

  palett.py list [--type seq|div|qual] [--source KILDE] [--cvd-safe] [-n N]
  palett.py recommend --type seq|div|qual [-n N] [--cvd-safe]
  palett.py get NAVN -n N [--format hex|css|css-vars|json|json-full|python] [--reverse] [--cvd protan|deutan|tritan]
"""
import argparse, json, sys
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parent.parent / "data" / "skalaer.json").read_text(encoding="utf-8"))
SCALES = DATA["scales"]
TYPES, SOURCES = DATA["types"], DATA["sources"]

# Machado, Oliveira & Fernandes (2009), alvorlighetsgrad 1.0
MACHADO = {
    "protan": [0.152286, 1.052583, -0.204868, 0.114503, 0.786281, 0.099216, -0.003882, -0.048116, 1.051998],
    "deutan": [0.367322, 0.860646, -0.227968, 0.280085, 0.672501, 0.047413, -0.011820, 0.042940, 0.968881],
    "tritan": [1.255528, -0.076749, -0.178779, -0.078411, 0.930809, 0.147602, 0.004733, 0.691367, 0.303900],
}
# Standardvalg (samme som skill-ens «raske standardvalg»); første som støtter N vinner
DEFAULTS = {
    "seq": {False: ["Blues", "YlGnBu", "viridis"], True: ["viridis", "cividis", "Blues"]},
    "div": {False: ["RdBu", "PuOr", "BrBG"], True: ["RdBu", "PuOr", "BrBG"]},
    "qual": {False: ["Set2", "Safe", "okabe_ito"], True: ["okabe_ito", "Safe", "Set2"]},
}


def find(name):
    norm = lambda x: "".join(ch for ch in x.lower() if ch.isalnum())
    low = norm(name)
    for s in SCALES:
        if norm(s["name"]) == low:
            return s
    close = [s["name"] for s in SCALES if low in norm(s["name"])]
    sys.exit(f"Ukjent skala «{name}»." + (f" Mente du: {', '.join(close)}?" if close else " Bruk `list`."))


def lo(n, s):
    return s["classes"].get(str(n))


def rng(s):
    ks = sorted(int(k) for k in s["classes"])
    return f"{ks[0]}–{ks[-1]}" if len(ks) > 1 else str(ks[0])


def simulate(hexes, kind):
    m = MACHADO[kind]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    g = lambda c: 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    out = []
    for h in hexes:
        rgb = [f(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]
        res = [min(1, max(0, g(sum(m[r * 3 + c] * rgb[c] for c in range(3))))) for r in range(3)]
        out.append("#" + "".join(f"{round(v * 255):02x}" for v in res))
    return out


def fmt(s, cols, n, how):
    nm = s["name"]
    if how == "hex":
        return ", ".join(cols)
    if how == "css":
        return f"background: linear-gradient(90deg, {', '.join(cols)});"
    if how == "css-vars":
        base = nm.lower().replace("_", "-")
        body = "\n".join(f"  --{base}-{i}: {c};" for i, c in enumerate(cols, 1))
        return f":root {{\n  /* {nm} – {TYPES[s['type']].lower()} ({SOURCES[s['source']]}), {n} klasser */\n{body}\n}}"
    if how == "json":
        return json.dumps(cols)
    if how == "json-full":
        return json.dumps({"navn": nm, "kilde": SOURCES[s["source"]], "type": TYPES[s["type"]], "kontinuerlig": s["continuous"],
                           "antall_klasser": n, "fargeblind_trygg": s["cvd_safe"], "farger": cols}, ensure_ascii=False, indent=2)
    if how == "python":
        var = "".join(ch if ch.isalnum() else "_" for ch in nm)
        body = ",\n".join(f'    "{c}"' for c in cols)
        return f"from matplotlib.colors import ListedColormap\n\n{var} = ListedColormap([\n{body}\n])"


def cmd_list(a):
    rows = [s for s in SCALES if (not a.type or s["type"] == a.type) and (not a.source or s["source"] == a.source)
            and (not a.cvd_safe or s["cvd_safe"]) and (not a.n or lo(a.n, s))]
    print("| Skala | Type | Kilde | Klasser | CVD-trygg |\n|---|---|---|---|---|")
    for s in rows:
        print(f"| {s['name']} | {TYPES[s['type']]} | {SOURCES[s['source']]} | {rng(s)} | {'ja' if s['cvd_safe'] else '–'} |")
    print(f"\n{len(rows)} skalaer.", file=sys.stderr)


def cmd_recommend(a):
    n = a.n
    for name in DEFAULTS[a.type][a.cvd_safe]:
        s = find(name)
        if lo(n, s):
            cols = lo(n, s)
            print(f"Anbefalt: {s['name']} ({SOURCES[s['source']]}, {TYPES[s['type']].lower()}), {n} klasser")
            print(fmt(s, cols, n, "hex"))
            return
    sys.exit(f"Ingen standardskala støtter {n} klasser for denne typen.")


def cmd_get(a):
    s = find(a.name)
    n = a.n or (5 if lo(5, s) else sorted(int(k) for k in s["classes"])[-1])
    cols = lo(n, s)
    if not cols:
        sys.exit(f"{s['name']} har ikke {n} klasser (støtter {rng(s)}).")
    cols = list(reversed(cols)) if a.reverse else list(cols)
    if a.cvd:
        cols = simulate(cols, a.cvd)
        print(f"# Simulert {a.cvd} – kun visuell sjekk, bruk ikke disse i leveransen.", file=sys.stderr)
    print(fmt(s, cols, n, a.format))


def main(argv=None):
    p = argparse.ArgumentParser(prog="palett.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("list"); l.add_argument("--type", choices=TYPES); l.add_argument("--source", choices=SOURCES)
    l.add_argument("--cvd-safe", action="store_true"); l.add_argument("-n", type=int); l.set_defaults(f=cmd_list)
    r = sub.add_parser("recommend"); r.add_argument("--type", choices=TYPES, required=True)
    r.add_argument("-n", type=int, default=5); r.add_argument("--cvd-safe", action="store_true"); r.set_defaults(f=cmd_recommend)
    g = sub.add_parser("get"); g.add_argument("name"); g.add_argument("-n", type=int)
    g.add_argument("--format", choices=["hex", "css", "css-vars", "json", "json-full", "python"], default="hex")
    g.add_argument("--reverse", action="store_true"); g.add_argument("--cvd", choices=MACHADO); g.set_defaults(f=cmd_get)
    a = p.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
