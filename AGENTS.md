# AGENTS.md â€” Pixel-Perfect GitHub Profile README

## Mission

Implement the GitHub Profile README exactly according to `PRD.md` and the visual reference assets. This is a faithful reproduction task, not a redesign.

## Before coding â€” mandatory asset inspection

The ownerâ€™s original reference folder is:

`references/`

It contains these exact files:

- `About.svg`
- `Activity.svg`
- `Header Polosan.png`
- `Header.svg`
- `Project.svg`
- `Stats.svg`

The Windows path may not be available in your execution environment. First inspect the repository. If the assets are already in `references/`, use them there. If they are not, ask the owner to copy the files from the local folder into the repository at:

`references/`

Do not claim to have inspected an asset that is not accessible. Do not substitute a guessed design or recreate a missing reference from memory.

Keep the original filenames and bytes unchanged. Write derived/generated assets only into `generated/`.

## Visual source-of-truth rules

- `Header Polosan.png` is the requested base header and its monitor must be blank by default.
- `About.svg` is the About section reference.
- `Stats.svg` is the Stats section reference.
- `Project.svg` is the Projects section reference.
- `Activity.svg` is the Activity section reference.
- `Header.svg` is a secondary header reference; do not replace the blank header unless explicitly requested.
- Inspect SVG source for exact dimensions, fills, strokes, text attributes, spacing, and embedded images. Render SVGs to PNG for visual inspection if needed.
- Inspect PNG dimensions and sample colors. Do not crop, stretch, or add margins unless the reference itself does so.
- The combined layout must follow: Header â†’ About â†’ Stats â†’ Projects â†’ Activity.

## Non-negotiable design requirements

1. Reproduce the reference geometry: dimensions, proportions, section spacing, card grid, padding, icon sizes, border radius, stroke width, and alignment.
2. Reproduce the reference typography. Use Pixel Operator for pixel headings and terminal-style elements. Use supporting fonts only as seen in the reference.
3. Do not introduce new colors, shadows, glow, gradients, badges, decorations, or alternate card styles.
4. Do not redesign, simplify, or make the page â€œmore modern.â€
5. Do not use one static full-page screenshot as the entire profile README. Sections and project data must remain dynamic.
6. Preserve text layout as closely as possible. Use clipping/ellipsis only where the reference uses it or where dynamic data would otherwise overflow.
7. If exact font embedding is unsupported by GitHub, render Pixel Operator text into SVG paths or generated raster assets at build time. Do not rely on GitHub loading a remote webfont.
8. Keep the blank monitor blank by default. If dynamic monitor content is enabled, create a separate generated image and never modify the original header asset.

## Dynamic data behavior

- About content comes from `profile.yml`/`config.json` and should use the owner profile facts supplied in the PRD. Keep it concise enough to fit the reference.
- Stats must be fetched from GitHub APIs. Never hardcode illustrative numbers.
- Projects must resolve from actual repository API data. Each project card links to its own canonical repository URL.
- Show repository name, description, stars, and primary language according to the reference card.
- Language icons must be selected from a deterministic mapping based on the repository's actual primary language. Use Devicon or Simple Icons and a fallback for unknown languages.
- Activity must use real GitHub contribution/activity data. Document the period, timezone, API source, and limitations.
- Do not fabricate missing data. Use an empty/reference-compatible state or `â€”`.
- Handle missing, renamed, private, or deleted repositories gracefully and log a useful warning without leaking secrets.

## Implementation and workflow

- Read `PRD.md` fully before implementation.
- Inspect repository structure and existing tooling; reuse the simplest suitable stack.
- Create a configuration file for username, About text, featured repos, project count, activity range, and monitor option.
- Create `.github/workflows/update-profile.yml` with daily schedule and manual dispatch.
- Use least-privilege GitHub token permissions.
- Add API retries/backoff and rate-limit handling.
- Add concurrency protection.
- Commit generated files only when there is a diff.
- Avoid workflow loops and never print secrets.
- Pin dependencies/actions according to repository conventions.

## Required visual validation

Do not finish after code generation alone.

1. Render each generated section at reference dimensions.
2. Create a full composite preview in the required section order.
3. Compare it with the original references.
4. Adjust font sizes, line breaks, spacing, icon positions, card dimensions, and colors until visually close.
5. Verify the project cards and links using actual API data.
6. Check SVG validity and image dimensions.
7. Save the preview to `generated/preview.png`.

If an asset is missing or an exact match is impossible, clearly report which reference was unavailable and what limitation remains. Never imply pixel-perfect completion without a visual comparison.

## Completion report

When finished, report:
- files created/modified
- workflow schedule and how to run manually
- required repository settings/secrets
- tests and validation performed
- location of the combined preview
- any remaining visual or API limitations

Do not modify or delete original reference assets.

