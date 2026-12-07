# Process diagram page — sources and how to rebuild

> **Conclusion:** this folder holds the agile process diagram page (`index.html`), three SVG diagrams of the target
> seven-step process with the spec files to rebuild them, and the tab bundle file. The seven-step process, Autopilot
> and the Research step shown in the diagrams are **(roadmap)**: the current release is still six steps, two gates
> ([PROCESS.md](../PROCESS.md)).

## 1. Files in this folder

The `docs/process/` folder contains:

| File | What it is |
|---|---|
| `index.html` | Reader page: embeds the three SVGs, captions, mode comparison table; works offline |
| `diagrams/agile-auto.svg` | Auto mode (default) of the target process (roadmap) |
| `diagrams/agile-manual.svg` | Manual mode: a person signs both gates |
| `diagrams/agile-autopilot.svg` | Autopilot (roadmap, no command yet) |
| `diagrams/*.spec.json` | Source spec of each diagram (type `workflow`, with a human lane and gates) |
| `diagrams/bundle.json` | Bundle file that joins the three diagrams and the comparison table into one tabbed page |

Illustrations of the sprint documents live in `../media/doc-*.svg`; the `RESEARCH.md` and `SUMMARY.html` images carry a
"roadmap" tag because those two files do not exist in the current release.

The diagrams are currently **Vietnamese only**; `index.html` has bilingual captions.

## 2. Build tool

The diagrams are built with the [agent-graph-studio](https://github.com/OPC-VN/agent-graph-studio) plugin (version
0.3.0, commit `65aa8bc`), skill `diagram-design`, Archify engine, fully local, nothing sent to the network. This repo
keeps only the SVGs and specs; the HTML page and PNG images exported by Graph Studio are not committed (rebuild them when
needed).

## 3. Rebuild

Run from a scratch folder (for example `.tmp/diagrams/`, already in `.gitignore`), with `GS` the path to the Graph Studio
repo:

```powershell
node $GS/scripts/diagram.cjs build --spec docs/process/diagrams/agile-auto.spec.json --out-dir .tmp/diagrams --name agile-auto --json
node $GS/scripts/diagram.cjs export --spec docs/process/diagrams/agile-auto.spec.json --html .tmp/diagrams/agile-auto.html --format both --json
```

Repeat both commands for `agile-manual` and `agile-autopilot`, then bundle the tabs:

```powershell
Copy-Item docs/process/diagrams/bundle.json .tmp/diagrams/
node $GS/scripts/diagram.cjs bundle --manifest .tmp/diagrams/bundle.json --out-dir .tmp/diagrams --name index --json
```

Exit code `3` means the target file already exists: delete the old copy in the scratch folder or change `--name`. Then
copy the new SVGs back to `docs/process/diagrams/`.

## 4. When editing a diagram

- Edit the `*.spec.json` file, never the SVG by hand.
- Keep the "roadmap" label in the subtitle until the seven-step process ships.
- Keep node labels to about 26 characters, at most 6 columns (`col` 0–5); put detail in `sublabel`.
- Write `Tier 1`…`Tier 5`, never an abbreviated tier label.

Read next: [PROCESS.md](../PROCESS.md) · [docs README](../README.md).
