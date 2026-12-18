# Ulanzi Skills

**English** · [简体中文](README.zh-CN.md)

Reusable agent skills for Ulanzi creators.

## [Ulanzi Buddy Asset Upload](skills/ugc-buddy-upload/SKILL.md)

Turn a Buddy decoration PNG, a STEP model, and your listing materials into one submission ZIP. The skill checks the files and helps you review the prefilled UGC form in seven languages.

**Local packaging works offline.** Web prefill requires a signed-in UGC site with Buddy submissions and ZIP import enabled. The packer never signs in or submits a work.

### Install in Codex

Ask Codex to install the skill from this repository.

> Install the skill at https://github.com/UlanziTechnology/skills/tree/main/skills/ugc-buddy-upload

For a manual install, copy the entire [ugc-buddy-upload](skills/ugc-buddy-upload) folder into `$CODEX_HOME/skills/` (default `~/.codex/skills/`). Keep the scripts and assets together. If you already have a customized copy, back it up before replacing it.

### Try it

> Use `$ugc-buddy-upload` to package the files in my Buddy project folder as version 1.0.0. Translate the supplied text into the seven required languages. Give me the ZIP and its SHA-256, then stop.

> Use `$ugc-buddy-upload` to import this ZIP into the UGC site I have open. Check all seven tabs and the banner order. Leave the form open for me to review.

### Prepare your files

Copy [meta.json](skills/ugc-buddy-upload/assets/meta.json) into your project folder. Paths are relative to that file.

| Field | What to supply |
| --- | --- |
| `icon` | The Buddy decoration PNG |
| `model` | A nonempty STEP model (`.stp` or `.step`) |
| `coverUrl` | Local path to a separate 2:1 PNG cover |
| `banner` | One to three 3:2 PNGs, in display order |
| `productName`, `overview`, `detailDesc` | Name, summary, and description in each language, up to 40, 300, and 1,000 characters respectively |
| `author`, `updateNote` | Author up to 32 characters and optional update note up to 1,000 |
| `version`, `uuid` | Use `1.0.0` and an empty UUID for a new asset. For an update, keep the original UUID and use the intended release version. |

Use plain text without emoji. The seven locales are Simplified Chinese, English, German, Japanese, Korean, Portuguese, and Spanish. Follow the exact locale keys in the template.

### Run the packer directly

With Python 3 available, run these commands from the repository root to install Pillow and build the ZIP. Choose an output file that does not already exist.

```sh
python3 -m pip install Pillow
python3 skills/ugc-buddy-upload/scripts/pack.py ./my-buddy/meta.json ./buddy-upload.zip
```

The packer checks image formats and ratios, STEP header and footer, required text, and archive integrity. The limits are 50 MiB compressed and 100 MiB unpacked. Check geometry and printability separately in CAD.

### Review before submitting

Drop the ZIP into the main file area of the UGC upload form. For updates, open the original work's edit form first. Check the category, version, author, languages, cover, and banner order. The skill submits for review only when explicitly requested.

**Keep the two ZIPs separate.** The submission ZIP includes listing materials. A compatible UGC site uploads those images separately and builds a three-file Studio download containing `meta.json`, the PNG, and the STP model.
