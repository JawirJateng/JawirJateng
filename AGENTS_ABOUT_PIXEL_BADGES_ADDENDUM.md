# AGENTS Addendum — About Pixel Badges

Implement technology badges inside the About section, inspired by:
https://github.com/alexandresanlim/Badges4-README.md-Profile

Treat that repository as a badge/logo catalog, not as a source of pixel styling. Build the pixel styling yourself to match the supplied profile references.

Initial configurable badge examples: JavaScript, PHP, Laravel, React, Next.js, Python. Only show technologies confirmed by the owner's profile or project metadata/configuration; never invent proficiency levels.

Visual requirements:
- Pixel Operator labels.
- Crisp pixel/rectangular corners and pixel-like border.
- Dark navy card background and existing green accent.
- Recognizable official technology logo, preferably from Simple Icons or Devicon.
- No default smooth pill badges, gradients, glow, or glossy effects.
- Keep the badge row compact and preserve the About card geometry in `references/About.svg`.

Generate static SVG badges during the workflow from a reusable template. Make badge data configurable in `profile.yml`/`config.json`. Ensure font compatibility by rendering Pixel Operator to SVG paths or raster if necessary. Provide text fallback for missing logos.

Validate SVGs, icon mappings, overflow, and compare the generated About section against the reference. Do not redesign the About section.
