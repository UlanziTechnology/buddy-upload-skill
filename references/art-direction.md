# Buddy cover and preview prompts

Use these plain-language instructions with any image tool that accepts references. For each picture, combine **the same assembly brief** with **one composition**. Replace brackets with verified details. Attach the actual reference images using the tool's native controls. An agent can also use the local compositor below without an image service.

## Prepare three references

1. **Decoration** — the creator's render of the model alone. Inspect the silhouette, orientation, materials, colours, markings and underside. Use the matching transparent decoration PNG when available. If given only STEP, render a front view in a CAD tool first. Confirm unspecified finishes with the creator if they affect the design. Without a way to inspect the model, request a render. A filename cannot establish the shape.
2. **Body** — [buddy_device_body.png](../assets/buddy_device_body.png), the complete silver base.
3. **Connector** — [buddy_device_top.png](../assets/buddy_device_top.png), the small metal mounting post.

Use only approved tools for the creator's files. Keep the original STEP and decoration PNG unchanged. Where the tool takes one reference, use the locally assembled preview as the reference for the entire product. If it cannot follow references reliably, keep the product layers intact and generate only the backdrop.

## Assembly brief for every image

> Create one polished studio product photograph of the supplied Buddy decoration mounted on its device. Match the decoration reference exactly, including [shape, key details, colour and finish]. Use the supplied silver body upright, seen from the front. Preserve the cylinder's proportions, fine brushed highlights, vertical JOBY Buddy marking, single green indicator near the foot and lower seam. Place one narrow silver post at the centre of the top rim. Seat the decoration's underside on the post, aligned with the body axis. Most of the post disappears inside the decoration. Leave a small visible joint with a tight contact shadow. Keep the original silhouette and relative scale. Light the whole assembly from the upper left with soft fill from the right. Ground it with a short, soft shadow. Use [accent colour] and [background tone] across the series. Exclude floating or duplicate parts, extra controls, invented markings, watermarks, borders, web cards, ratings and interface elements.

For visual alignment, the Studio front view uses a body about 135 units wide by 200 high and a post about 22 wide by 44 high. Its lower end sits behind the rim. Scale the decoration using the creator's references. These are layout guides, not manufacturing dimensions.

## Cover · one 2:1 PNG · cover.png

> Frame a wide landscape cover at 2:1, ideally 2048 × 1024. Place the assembled Buddy around two thirds across the frame, with the entire product visible and room above the decoration and below the foot. Use a pale seamless background with one bold sweeping curve picked up from the model's colour or silhouette. Reserve the left side for [approved short title, or leave blank]. Use bold, compact typography in at most two lines. Keep the subject legible at thumbnail size. Add no other text.

## First preview · 3:2 PNG · banner-1.png

> Compose a fresh 3:2 landscape product poster, ideally 1536 × 1024. Show the full assembled device at about four fifths of the image height on a low plinth whose shape echoes [specific model detail]. Match the cover's finish and lighting. Make the attachment point and the green light easy to see. For a text-free image, centre the device and use a softly lit backdrop. For an editorial poster, shift it to the right and place [approved heading] and [up to three supplied short callouts] on the left with simple line icons. Keep typography clear of the device. Show one continuous scene.

## Optional previews · 3:2 PNG each

- **banner-2.png** — “Bring the camera closer to show [verified surface detail] and where the decoration meets the post and rim. Keep the whole decoration visible. Use the same front angle and palette. Leave out text.”
- **banner-3.png** — “Place the complete Buddy on a quiet, naturally lit desk. Keep the model in focus and the background softly blurred. Retain the same materials, scale and assembly. Leave out text.”

Use only distinct views that add information. Omit unsupported claims. For precise lettering, leave space and typeset approved copy after rendering. When a tool cannot output the exact ratio, extend the background or trim spare margins without stretching or clipping the product. Export real PNGs.

## Offline composition

From the skill root, use Python 3 with Pillow 9.1 or newer. Supply a transparent, front-facing PNG with the mount at bottom centre. Exclude the device, floor, cast shadow and background from this input.

```sh
python3 scripts/render.py ./my-buddy/icon.png ./my-buddy/art --title 'Mushroom|Buddy' --scale 1.2
```

Replace the example title with approved copy or omit `--title` for a centred, text-free cover. Use `--font` with a suitable font file for non-ASCII text or where no default font is available. Set `--accent '#D73729'` to override the automatic colour. `--scale` is the visible decoration width divided by the body width. Adjust it from the actual reference. For an off-centre mount, use a custom composition.

## Review before handoff

1. View each finished picture at full size and at thumbnail size. Compare the model, post contact, scale, single LED, lettering and shadows against the references. Correct any mismatch. Automated file checks cannot assess these details.
2. Run `python3 scripts/check_images.py --cover ./my-buddy/art/cover.png --banner ./my-buddy/art/banner-1.png`. Append additional preview paths after the first in display order.
3. Use `"coverUrl": "art/cover.png"` and `"banner": ["art/banner-1.png"]` in the project metadata for this example. Include only the actual previews. The hardware references stay in the skill. The original decoration stays in `icon`.
