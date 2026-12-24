# Project types and languages

A project type says what the project is for, and it is given with `--type`. A language is detected from the project's own files. Neither one adds starter code or a package file.

## The eight types

| Type | Folders in `_local/`, every profile | Tracked files, `standard` and `public` | Ignore lines | Sentences in the "Gotchas" section of `AGENTS.md` |
|---|---|---|---|---|
| `agent-plugin` | none | none | `_output/` | Run `claude plugin validate .` before a commit. Never edit a generated manifest by hand. A skill's folder name matches the name in its `SKILL.md`. A plugin's own `CLAUDE.md` is not loaded for people who install it, so their instructions belong in a skill |
| `desktop-app` | `_releases/`, `backup/`, `sandbox/` | `DESIGN.md` | `target/`, `node_modules/`, `dist/` | Run the checks for both halves. Edit `src-tauri/src/lib.rs`, not `main.rs`. Treat a change in `src-tauri/capabilities/` as a security change |
| `editor-plugin` | `_test-vaults/`, `marketplace/` | `DESIGN.md`, only if the plugin has an interface | `node_modules/`, `main.js` | Test in a vault under `_local/_test-vaults/`, never a real one. Keep `manifest.json` and `versions.json` in step. Obsidian release tags have no `v` |
| `website` | `pages/` | `DESIGN.md` | `node_modules/`, `dist/` | Never edit the built output. Change the source and rebuild. With an answer: the preview and build commands |
| `cad` | `calibration/`, `models/` | none | `*.FCBak`, `*-backups/` | Never rewrite a binary model. Change its source and export again. Record the tool version and printer settings used in a test. With an answer: which files are the sources |
| `writing` | `corpus/`, `drafts/` | `STYLE.md` | none | Do not rewrite prose unless asked. Follow `STYLE.md`, except in `minimal`. With an answer: the manuscript folder and the export command |
| `data-catalog` | none | `data/README.md` | none | Check every entry before a commit. Never edit a generated index by hand. With an answer: the schema and the command that checks entries |
| `general` | none | none | none | none |

Rules for this table:

- **Folders in `_local/`** are created in every profile. **Tracked files** are created in `standard` and `public` only.
- **Ignore lines** are always added, in every profile.
- **Sentences** go into the "Gotchas" section of an `AGENTS.md` that this run creates, one bullet for each. An `AGENTS.md` that already exists is left alone.
- A sentence after "With an answer" is written only when the maintainer gave that fact. Write the fact as a sentence, such as "Preview with `npm run dev`, and build with `npm run build`."
- All three `desktop-app` sentences are about Tauri. Write them only when `src-tauri/` exists.
- All three `editor-plugin` sentences are about Obsidian. Write them only when the project is an Obsidian plugin, which has a `manifest.json` with an `id` and a `minAppVersion`, or when the maintainer says it is one.
- `editor-plugin` gets a `DESIGN.md` only when the plugin has an interface. Ask in the question about project facts, also when `AGENTS.md` exists. With no answer, create no `DESIGN.md`.
- `cad` also adds three lines to `.gitattributes`. They are in `seed-templates.md`.

## The one question about project facts

Ask it only for these types, and only when this run creates a file that needs the answer. That is `AGENTS.md`, `DESIGN.md` for `editor-plugin`, or `data/README.md` for `data-catalog`:

| Type | Ask for |
|---|---|
| `editor-plugin` | Whether the plugin has an interface, and whether it is for Obsidian if the files do not show it |
| `website` | The preview command and the build command |
| `cad` | Which files are the sources |
| `writing` | The manuscript folder and the export command |
| `data-catalog` | The schema, and the command that checks entries |

## Rows for `_local/README.md`

Add a row for each folder that the type adds:

| Folder | What goes here | Created |
|---|---|---|
| `_releases/` | Builds and notes for a coming release | at the start |
| `backup/` | A copy made before a risky change | at the start |
| `sandbox/` | A throwaway place to run the app | at the start |
| `_test-vaults/` | Vaults for testing the plugin | at the start |
| `marketplace/` | Texts and images for the plugin's listing | at the start |
| `pages/` | Drafts and copies of pages | at the start |
| `calibration/` | Printer and tolerance tests | at the start |
| `models/` | Exports, and models someone else made | at the start |
| `corpus/` | Texts to learn from | at the start |
| `drafts/` | Writing that is not finished | at the start |

## Proposing a type

When `--type` is not given, look for these signs and propose the first type that fits. With no sign, propose `general`. The maintainer decides.

| Sign | Type |
|---|---|
| `.claude-plugin/`, `.codex-plugin/` or a `SKILL.md` | `agent-plugin` |
| `src-tauri/`, or Electron in `package.json` | `desktop-app` |
| A `manifest.json` with `minAppVersion` | `editor-plugin` |
| An Astro, Vite, Hugo or Jekyll configuration, or an `index.html` at the root | `website` |
| `.scad`, `.FCStd`, `.step`, `.stl` or `.3mf` files | `cad` |
| A folder of chapters, or mostly prose files | `writing` |
| A folder of many small YAML or JSON entries | `data-catalog` |

## Languages

| Found | Ignore lines | Offered, never automatic |
|---|---|---|
| `pyproject.toml` | `__pycache__/`, `*.py[cod]`, `.venv/`, `.pytest_cache/`, `.ruff_cache/`, `dist/` | A setting that tells pytest to skip `_local/` |
| `package.json` | `node_modules/`, `dist/`, `coverage/`, `*.tsbuildinfo` | A setting that tells the linter to skip `_local/` |

With neither file, add no language lines. Look for both, because a project can have two languages. The offers in the last column are the row about tests and linting in the "Needs a look" table of `reconciliation-rules.md`.
