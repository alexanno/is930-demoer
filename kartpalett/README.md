# 🎨 Kartpalett

> Riktig fargeskala til tematiske kart – som plugin for AI-agenter.

Kartpalett gir agenten (og deg) 75 fargeskalaer fra **ColorBrewer**, **CARTOColors**, **Viridis-familien** og **Okabe–Ito**, med
beslutningsstøtte (sekvensiell / divergerende / kvalitativ, klasseantall, fargeblind-sikkerhet) og ferdige koder som HEX, CSS, JSON og matplotlib.
Alle verdier er hentet direkte fra kildenes egne datasett.

Repoet inneholder tre ting:

| Del | Hva | Hvor |
|---|---|---|
| **Plugin** | Skill + datafil + CLI-skript | [`plugins/kartpalett`](plugins/kartpalett) |
| **Marketplace** | Gjør plugin-en installerbar | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) |
| **Eksempel** | Interaktiv HTML-side med kartforhåndsvisning, CVD-simulering og eksport | [`demo/index.html`](demo/index.html) |

## Installer

**Claude Code**

```
/plugin marketplace add alexanno/kartpalett
/plugin install kartpalett@kartpalett
```

**Andre agenter** (Codex, Cursor, Gemini CLI …): skill-en følger Agent Skills-formatet og repoet har en [`AGENTS.md`](AGENTS.md).
Kopier eller lenk `plugins/kartpalett/skills/fargeskalaer/` til agentens skills-mappe, eller klon repoet og la agenten lese `AGENTS.md`.

## Bruk

Be agenten om hjelp, f.eks. «Hvilken fargeskala bør jeg bruke til et kart over arbeidsledighet per kommune, fargeblind-trygt?»
Skill-en aktiveres automatisk. Skriptet kan også kjøres direkte (kun Python 3, ingen pakker):

```bash
S=plugins/kartpalett/skills/fargeskalaer/scripts/palett.py
uv run $S recommend --type seq -n 5 --cvd-safe
uv run $S list --type div --cvd-safe
uv run $S get RdBu -n 7 --format css-vars
uv run $S get Viridis -n 6 --cvd deutan     # simulert fargeblindhet
```

Formater: `hex`, `css`, `css-vars`, `json`, `json-full`, `python`.

## Eksempelsiden

Åpne [`demo/index.html`](demo/index.html) i nettleseren (ett selvstendig dokument, ingen avhengigheter), eller:

```bash
uv run python -m http.server -d demo
```

Den viser skalaene på en syntetisk kartflate, simulerer protanopi/deuteranopi/tritanopi (Machado m.fl. 2009) og eksporterer kodene.

## Utvikling

```bash
uv run python -m unittest discover tests
```

Dataen ligger i [`skalaer.json`](plugins/kartpalett/skills/fargeskalaer/data/skalaer.json); referansetabellene i `references/` er lesbare oppslag for agenter uten skriptstøtte.

## Kilder

[ColorBrewer](https://colorbrewer2.org) (Brewer & Harrower) · [CARTOColors](https://carto.com/carto-colors) ·
[Viridis](https://bids.github.io/colormap/) (van der Walt & Smith) · Okabe & Ito (2008) *Color Universal Design*.
Full liste: [`references/kilder.md`](plugins/kartpalett/skills/fargeskalaer/references/kilder.md).

## Lisens

MIT. Fargepalettene tilhører sine opphavspersoner og kilder (se lenkene over).
