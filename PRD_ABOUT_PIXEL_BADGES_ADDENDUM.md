# PRD Addendum — Pixel Technology Badges in About

## Requirement

Add a compact technology badge row to the About section, inspired by the curated badge collection:
https://github.com/alexandresanlim/Badges4-README.md-Profile

The badges must fit the existing About card and preserve the reference composition.

## Technology list

Make the list configurable in `profile.yml` or `config.json`. Initial examples requested:

- HTML
- CSS
- Javascript
- Typescript
- Python
- PHP
- Laravel
- Next.Js
- Docker
- MySQL
- Postgres
- Qgis
- Argis

Only display technologies supported by the owner's profile/project data or explicitly configured. Do not infer skill level.

## Pixel style

- Pixel Operator for badge labels.
- Crisp rectangular or stepped pixel corners; no smooth pill shape.
- Dark navy/charcoal fill matching the About card.
- Existing green accent, with technology logos in recognizable brand colors.
- No gradients, glow, glossy effects, or unrelated decoration.
- Use official/reliable logos from Simple Icons, Devicon, or the curated badge source; do not invent logos.
- Do not simply paste default Shields.io pill badges if they conflict with the pixel-art style.

## Implementation

Generate static SVG badge assets from a reusable template during the profile build. Render Pixel Operator to paths or raster if needed for GitHub compatibility. Badge data and logo mapping must be configuration-driven. Use a text fallback when a logo is unavailable.

## Acceptance criteria

- About includes pixel-themed technology badges.
- Badge row matches the supplied About reference and does not distort card layout.
- Badge list can be changed through configuration.
- SVG validity, icon mapping, text overflow, and visual comparison are tested.
- Badge labels are static skill/tool labels; they are not live stats.
