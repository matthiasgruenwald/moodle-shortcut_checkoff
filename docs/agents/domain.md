# Domain Docs

## Vor der Arbeit lesen

- `GLOSSARY.md` im Repository-Stamm
- passende Entscheidungen unter `docs/adr/`, sobald sie existieren

Fehlende Dateien werden dabei nicht beanstandet. Das Glossar und Architekturentscheidungen entstehen nur bei tatsächlichem Bedarf.

## Struktur

Dies ist ein Single-Context-Repository:

```text
/
├── GLOSSARY.md
└── docs/
    └── adr/
```

## Gemeinsame Sprache

In Issues, Vorschlägen, Tests und Dokumentation sind die Begriffe aus `GLOSSARY.md` zu verwenden. Neue, noch unklare Begriffe werden mit `/domain-modeling` geschärft. Widersprüche zu bestehenden ADRs werden ausdrücklich benannt.
