# Kartpalett – instruksjoner for AI-agenter

Dette repoet er en plugin/skill for valg av fargeskalaer til tematiske kart.
Fungerer i alle agenter som støtter AGENTS.md eller Agent Skills (Claude Code, Codex, Cursor, Gemini CLI m.fl.).

**Bruk:** Når oppgaven gjelder fargeskala for kart/diagram, les
`plugins/kartpalett/skills/fargeskalaer/SKILL.md` og følg arbeidsflyten der.
Hent fargekoder med skriptet i stedet for å gjette:

```bash
uv run plugins/kartpalett/skills/fargeskalaer/scripts/palett.py recommend --type seq -n 5 --cvd-safe
uv run plugins/kartpalett/skills/fargeskalaer/scripts/palett.py get Blues -n 5 --format json
```

**Utvikling:** Kilden til sannhet er `plugins/kartpalett/skills/fargeskalaer/data/skalaer.json`.
Test med `uv run python -m unittest discover tests`. Ingen eksterne avhengigheter.
Oppgi alltid originalkildene (se `references/kilder.md`) når du anbefaler en skala.
