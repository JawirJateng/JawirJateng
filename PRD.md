# PRD — Pixel-Perfect Automated GitHub Profile README

## 1. Project Overview

Build an automated GitHub Profile README for the account owner, using the supplied visual assets as the **authoritative design reference**.

The output must reproduce the reference composition as closely as technically possible, while keeping About, GitHub Stats, Projects, and Activity data dynamic through a scheduled GitHub Actions workflow.

This is not a redesign brief. Do not modernize, simplify, reinterpret, or replace the supplied design.

## 2. Source of Truth: Reference Assets

Original local Windows directory:

`D:\Vscode\Profile_Github\Referance`

Files currently in that directory:

| File | Intended role |
|---|---|
| `Header Polosan.png` | Primary header image: pixel-art room with blank monitor |
| `Header.svg` | Header design reference / alternate header asset |
| `About.svg` | About section visual reference |
| `Stats.svg` | Stats section visual reference |
| `Project.svg` | Project cards visual reference |
| `Activity.svg` | Activity section visual reference |

### Required repository location

The Windows path is available only on the owner's computer. Before implementation, copy the files into the repository:

`references/`

Keep the filenames intact, including the space in `Header Polosan.png`. Do not rename, overwrite, optimize, or modify the original reference files. Generated or processed files must be written to a separate `generated/` directory.

### Priority when references differ

1. `Header Polosan.png` is the base header requested by the owner. Its monitor is blank in the base state.
2. Each section's matching SVG is the primary reference for that section.
3. The combined reference preview is used to validate overall order, spacing, and visual rhythm.
4. `Header.svg` is a secondary header reference; do not replace the blank-header base with it unless the owner explicitly requests that behavior.

If an SVG contains embedded raster content, inspect its rendered appearance and preserve it as a visual reference. Do not assume its text/font is editable.

## 3. Goals

- Match the supplied reference images as closely as possible.
- Preserve the exact section order: Header → About → Stats → Projects → Activity.
- Use Pixel Operator for pixel-style headings and terminal-style elements.
- Automatically retrieve and refresh GitHub information.
- Make each project card link to its actual repository.
- Show the correct language icon based on repository metadata.
- Keep the profile update process automated and reproducible.
- Provide a combined preview for visual QA after each build.

## 4. Non-goals

- Redesigning the page.
- Introducing new colors, gradients, decorative icons, or components not present in the reference.
- Replacing the pixel aesthetic with a generic GitHub profile template.
- Displaying fabricated stats, projects, contributions, or activity.
- Using one static full-page screenshot as the entire README.
- Relying on JavaScript, custom CSS, or remote webfonts executing inside GitHub's README renderer.

## 5. README Section Order and Requirements

### 5.1 Header — blank monitor base

- Use `references/Header Polosan.png` as the exact base visual.
- Preserve original aspect ratio and framing; do not crop, stretch, add white margins, or add an external border.
- Keep the monitor blank by default.
- Optional dynamic monitor feed may show a recent repository update / commit summary only if enabled in configuration.
- If enabled, generate a separate derived image; never alter the source file.
- Feed text must be short, sanitized, clipped to the screen, and use the pixel/terminal style from the reference.
- On API failure or missing activity, leave the monitor blank.
- Do not add watermark or unrelated text.

### 5.2 About

- Match `references/About.svg` as closely as possible: dimensions, alignment, font sizes, line breaks, colors, spacing, borders, and decorative details.
- About text should be based on the owner's known profile and project interests, but editable in a configuration file.
- Suggested factual content: Geography student; geospatial analysis and remote sensing; GIS; web development; technology projects.
- Do not add private personal data.
- Do not invent employment, awards, credentials, or links.
- Keep copy within the reference's visual line count; truncate or wrap intentionally to prevent overflow.

### 5.3 Stats

- Match `references/Stats.svg` exactly in visual structure.
- Populate values from GitHub API, not hardcoded sample numbers.
- Possible fields, only if supported by the reference: public repository count, followers, total public stars, contributions within a declared period, and other metrics visibly present in the reference.
- Preserve the metric labels and ordering shown by the reference. If a field cannot be retrieved, use the reference-compatible fallback (`—`) or omit that field without changing layout.
- Clearly define contribution period and calculation. Do not conflate commits with GitHub contributions.
- Avoid adding extra stats not present in the reference.

### 5.4 Projects

- Match `references/Project.svg` card layout exactly: card dimensions, grid, gap, icon size, padding, border, radius, title baseline, description, star row, and language row.
- Project names must link directly to the repository URL returned by GitHub.
- Card content must be fetched dynamically from public repository metadata:
  - repository name
  - description
  - stars
  - primary language
  - repository URL
- Use featured repository names from configuration if provided. Resolve each name via API; skip missing or inaccessible repos and log a warning.
- If no featured list is configured, use a documented fallback ordering (e.g. recently updated public repositories) while excluding forks unless explicitly enabled.
- Language logo must match the repository's primary language. Use a deterministic mapping to Devicon or Simple Icons; include a safe fallback for unknown/empty language.
- Do not invent project descriptions, language, star count, or repository links.
- Limit project count to the number of cards supported by the reference layout. Preserve the same grid arrangement.

### 5.5 Activity

- Match `references/Activity.svg` exactly in layout, contribution visualization, colors, labels, and spacing.
- Use real GitHub contribution/activity data.
- Prefer GitHub GraphQL contribution data for contribution calendar if the token and endpoint permit it; otherwise use an honest REST/events fallback and document the shorter data window.
- Do not claim private contributions unless authorized data explicitly includes them.
- Use an explicit time range and timezone for daily aggregation.
- If data is unavailable, render a reference-compatible empty state instead of fabricated activity.

## 6. Typography

### Required pixel font
- Use **Pixel Operator** for pixel-style headings, section labels, terminal-style symbols, and pixel display text matching the reference.
- Do not substitute a different pixel font without approval.

### Supporting fonts
- Use the exact font appearance from the supplied SVG references wherever inspectable.
- For ordinary body text, use the font stack/appearance in the reference (typically system sans-serif).
- For terminal or technical metadata, use the reference's monospace appearance.

### GitHub rendering constraint
GitHub README does not reliably load arbitrary webfonts or custom CSS. Therefore:
- Do not depend on an external CSS font import.
- Include the licensed Pixel Operator font file in the build assets if permitted, and render text into SVG paths or raster assets during generation; alternatively use a verified local font renderer.
- Ensure the rendered output visually matches Pixel Operator even when GitHub does not have the font installed.
- Keep accessible text/link labels in README where possible.

## 7. Design Tokens and Visual Fidelity

Do not infer new design tokens if they can be measured from the reference files. Extract exact colors, dimensions, and font sizes from the SVG source where available; inspect PNG pixels for raster references.

When values are not directly extractable, sample/measure the reference and document the approximation.

Required visual constraints:
- Same dark background and pixel-room aesthetic.
- Same green accent and muted text colors.
- Same card fill, border color, radius, and stroke weight.
- Same section heading treatment and dashed/divider lines where present.
- Same relative spacing and alignment.
- No unsolicited shadows, glow, gradients, or new UI decoration.
- Preserve the visual hierarchy and relative component sizes.

## 8. Technical Architecture

### Configuration
Create `profile.yml` or `config.json` for:
- GitHub username
- About copy
- featured repository names
- project count
- dynamic monitor toggle
- activity period
- display options

The config must not contain secrets.

### Data sources
- GitHub REST API for repositories, stars, descriptions, languages, followers, and public metadata.
- GitHub GraphQL API for contribution calendar when available.
- GitHub Actions `GITHUB_TOKEN` with least privilege; use an additional secret only when technically required and documented.

### Generator
Choose a simple maintainable stack already compatible with the repository (Python or Node). Do not add a large framework without justification.

Pipeline:
1. Checkout repository.
2. Install pinned dependencies.
3. Load configuration and reference assets.
4. Fetch GitHub data with retries/backoff and rate-limit handling.
5. Normalize data and apply featured repo selection.
6. Generate section images/assets matching the references.
7. Assemble README in the exact section order.
8. Validate SVG/PNG output, links, dimensions, and README markers.
9. Create combined preview.
10. Commit generated changes only if there is a diff.

## 9. GitHub Actions

Create `.github/workflows/update-profile.yml`.

Triggers:
- `schedule` daily (choose a stable UTC time and document local Indonesia time).
- `workflow_dispatch` for manual runs.
- `push` to generator/config/template changes.

Requirements:
- Minimal permissions.
- `contents: write` only for the job that commits generated output.
- Concurrency group to prevent simultaneous writes.
- Retry transient API errors with backoff.
- Never print tokens or secrets.
- Commit only when generated files changed.
- Avoid self-triggering commit loops.
- Pin actions to stable versions or SHA according to repository policy.

## 10. README Implementation

- README must contain all sections in the exact order.
- Prefer generated section images/cards when necessary to preserve exact visual fidelity.
- Use actual links for each project card.
- Include a `Design References` section only if the owner wants documentation visible on the profile; otherwise keep reference documentation in `PRD.md` and `AGENTS.md` so it does not alter the designed profile layout.
- Reference assets are design inputs, not content to display as an extra section.
- Do not expose local Windows paths in the rendered profile README; use relative repository paths in docs and workflow.

## 11. Visual QA — Mandatory

After every implementation/build:
1. Render each generated section at the same dimensions as its reference.
2. Render the full composite in the correct order.
3. Compare generated sections with the reference assets.
4. Check text baselines, line breaks, card boundaries, icon alignment, section gaps, and clipping.
5. Correct differences before considering the task complete.
6. Include a preview image in `generated/preview.png`.

Acceptance target: visually near-identical to the supplied references. Any unavoidable differences caused by dynamic text or GitHub renderer limitations must be documented; do not silently redesign around them.

## 12. Acceptance Criteria

- [ ] The six reference assets are present under `references/` with original filenames.
- [ ] Original reference files remain unchanged.
- [ ] README order is Header → About → Stats → Projects → Activity.
- [ ] Header base is `Header Polosan.png`, monitor blank by default.
- [ ] About matches its reference and uses editable configuration.
- [ ] Stats values are real and refreshed automatically.
- [ ] Project cards match reference geometry and link to actual repos.
- [ ] Language icon matches each repository's primary language.
- [ ] Activity uses actual contribution/activity data and honest fallback behavior.
- [ ] Pixel Operator is used/rendered for pixel text.
- [ ] Workflow runs on schedule and manually.
- [ ] Workflow commits only when changes exist.
- [ ] No secrets appear in README, generated assets, or logs.
- [ ] Combined preview is generated and reviewed.
- [ ] No new visual elements or redesigns are introduced.

## 13. Deliverables

- `README.md`
- `PRD.md`
- `AGENTS.md`
- `profile.yml` or `config.json`
- generator source and dependency lock
- `.github/workflows/update-profile.yml`
- `references/` containing original source assets
- `generated/` assets
- tests and validation scripts
- `generated/preview.png`
- setup and troubleshooting documentation
