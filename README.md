# Ulanzi Buddy Asset Upload

**English** · [简体中文](README.zh-CN.md)

Create a matching cover and assembled Buddy previews from your model. Check the PNGs, package the artwork with the original decoration and STEP file, and review the prefilled UGC form in seven languages.

**Local packaging works offline.** Web prefill requires a signed-in UGC site with Buddy submissions and ZIP import enabled. The packer never signs in or submits a work.

## Install in Codex

Ask Codex to install the skill from this repository.

> Install the skill at https://github.com/UlanziTechnology/buddy-upload-skill

For a manual install, copy [SKILL.md](SKILL.md), [agents](agents), [assets](assets), [references](references), and [scripts](scripts) into `$CODEX_HOME/skills/ugc-buddy-upload/` (default `~/.codex/skills/ugc-buddy-upload/`). Back up any customized version first.

Other agents can follow [SKILL.md](SKILL.md) and use the [plain-language image prompts](references/art-direction.md) with their preferred image tool. Keep the same folder layout.

## Try it

> Use my model and the supplied Buddy base and connector to create a 2:1 cover and a 3:2 preview. Use the approved title on the cover. Show the assembled device without extra text in the preview. Check both PNGs.

> Use `$ugc-buddy-upload` to package the files in my Buddy project folder as version 1.0.0. Translate the supplied text into the seven required languages. Give me the ZIP and its SHA-256, then stop.

> Use `$ugc-buddy-upload` to import this ZIP into the UGC site I have open. Check all seven tabs and the banner order. Leave the form open for me to review.

## Prepare your files

Copy [meta.json](assets/meta.json) into your project folder. Paths are relative to that file.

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

## Generate and check images locally

The [image guide](references/art-direction.md) includes separate prompts for the cover, full device, close-up and desktop scene. The [body](assets/buddy_device_body.png) and [post](assets/buddy_device_top.png) are bundled. Start with the creator’s model render. If you only have STEP, export a front render from CAD first.

The offline compositor uses a transparent front PNG of the decoration alone. Run these commands from the skill root in a Python environment with Pillow 9.1 or later.

```sh
python3 -m pip install "Pillow>=9.1"
python3 scripts/render.py ./my-buddy/icon.png ./my-buddy/art --title 'Mushroom|Buddy'
python3 scripts/check_images.py --cover ./my-buddy/art/cover.png --banner ./my-buddy/art/banner-1.png
```

Replace the example title or omit it. This produces a 2048 × 1024 cover and a 1536 × 1024 preview. Other pixel dimensions work at the exact ratios above. Set `coverUrl` to `art/cover.png` and `banner` to `["art/banner-1.png"]` in your copy of `meta.json`. Keep the decoration in `icon`. Inspect the assembly and lettering visually.

## Run the packer directly

With Python 3 available, run these commands from the repository root to install Pillow and build the ZIP. Choose an output file that does not already exist.

```sh
python3 -m pip install "Pillow>=9.1"
python3 scripts/check_images.py ./my-buddy/meta.json
python3 scripts/pack.py ./my-buddy/meta.json ./buddy-upload.zip
```

The checker reports each file's format, dimensions, ratio and byte count. It exits with a nonzero status on failure. The packer repeats these checks and verifies the STEP header and footer, required text, and archive integrity. The limits are 50 MiB compressed and 100 MiB unpacked. Check geometry and printability separately in CAD.

## Review before submitting

Drop the ZIP into the main file area of the UGC upload form. For updates, open the original work's edit form first. Check the category, version, author, languages, cover, and banner order. The skill submits for review only when explicitly requested.

**Keep the two ZIPs separate.** The submission ZIP includes listing materials. A compatible UGC site uploads those images separately and builds a three-file Studio download containing `meta.json`, the PNG, and the STP model.
