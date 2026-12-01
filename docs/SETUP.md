# Profile README generator

The page is generated, never hand-edited. `src/build.py` fetches live GitHub
data, renders five section PNGs plus four project cards, and rewrites
`README.md`.

## Run locally

```powershell
pip install -r requirements.txt
python src/build.py                      # live GitHub data, no token
$env:GITHUB_TOKEN = "ghp_..."            # optional: GraphQL calendar + commit totals
python src/build.py
python src/build.py tests/fixtures/snapshot.json   # offline, from the fixture
python tests/check.py                    # self-check
python tools/snapshot.py                 # refresh the fixture
```

Outputs land in `generated/`; `generated/preview.png` is the full 880x1564 page.

Live runs use whatever the environment provides. In Actions `GITHUB_TOKEN` is set
by the workflow, so the GraphQL contribution calendar and `totalCommitContributions`
are used. A local run without a token falls back to the public contribution page and
the commit search API, and the README comment records which source was used.

## Automation

`.github/workflows/update-profile.yml`

- every 30 minutes at `:07` and `:37`, off the top of the hour. This is the
  shortest interval this repository actually receives: a temporary probe with
  `*/5` was never started in 90 minutes and the `*/15` cron produced nothing
  in five hours, while the repository's old 2-hour cron did fire.
- `workflow_dispatch` for a manual run
- `repository_dispatch` type `profile-update`, sent by the project repositories,
  so a push in a project refreshes the header monitor within minutes
- rebuilds on push to `src/`, `assets/`, `config.json`, `tools/`, the workflow
- build job is read-only; a second job commits and pushes only when
  `README.md` or `generated/` actually changed
- `concurrency: update-profile` with `cancel-in-progress`

Required repository settings: Actions must be enabled. Nothing else: the commit
job already grants itself `permissions: contents: write`, so the repository-wide
default token permission can stay read-only. No personal access token or secret is
needed; the workflow's built-in `GITHUB_TOKEN` provides both the REST/GraphQL
data and the push.

The repository must be named exactly `JawirJateng` (the account name) for GitHub
to render its `README.md` on the profile page. A repository with any other name
works as a normal repository but is not shown on the profile.

## Push-triggered refresh

A push to a project repository cannot start a workflow in this repository by
itself. Each project repository gets a small workflow instead:

1. Copy `docs/notify-profile.yml` to `.github/workflows/notify-profile.yml` in that
   project repository.
2. Add the Actions secret `PROFILE_DISPATCH_TOKEN` there: a personal access token
   with `repo` scope, owned by the profile account.
3. Push. The workflow POSTs `repository_dispatch` type `profile-update` to
   `JawirJateng/JawirJateng`, and this repository rebuilds.

`tools/setup_notify.py` does steps 1 and 2 for a list of repositories (`python
tools/setup_notify.py JawirJateng/Repo ...`); it reads the stored git credential and
never writes a token to disk. The header monitor then shows the pushed commit
subjects on the next run.

## First push

```powershell
git init
git add .
git commit -m "feat: pixel-perfect automated profile README"
git branch -M main
git remote add origin https://github.com/JawirJateng/JawirJateng.git
git push -u origin main
```

If the remote repository does not exist yet, create it on GitHub first (public,
empty, no README), then push. After the first push, open the Actions tab and run
`Update profile` once with `Run workflow`; the scheduled run takes over from
there.


## Configuration

`config.json`

| key | meaning |
| --- | --- |
| `username` | account rendered and fetched |
| `about.name` | display name; falls back to the GitHub profile name |
| `about.tagline` | overrides the GitHub bio; leave empty to use the bio as-is |
| `about.line2` | second About line; when set it replaces the generated sentence entirely |
| `about.techs` | technology badges drawn in About; labels are matched to bundled icons, unmapped ones render text-only. Longer lists wrap onto a second row automatically. |
| `projects.featured` | repository names pinned to the four cards |
| `projects.max` | card count; the layout has fixed slots for four |
| `projects.include_forks` | allow forks in the fallback ordering |
| `activity.weeks` | contribution calendar width, 26 weeks |
| `activity.timezone` | account timezone recorded in the README data comment |
| `monitor.enabled` | `true` draws the terminal commit feed into the derived header; `false` keeps the monitor blank |

## Data sources

| figure | source | notes |
| --- | --- | --- |
| About name | `GET /users/{login}` `name`, unless `about.name` is set | |
| About line | `GET /users/{login}` `bio` + the most recently pushed project | renders `<bio>. Working on <repo> right now.`, the sentence About.svg shows |
| About counts | `GET /users/{login}` and repo star sum (forks excluded) | |
| Header monitor | `GET /repos/{repo}/commits` for the most recently pushed projects | painted onto the derived header only; the source PNG is untouched |
| COMMITS | GraphQL `totalCommitContributions` with a token, else `GET /search/commits` filtered to the same window | commits authored in the last 12 months, default branches only |
| PULL REQUESTS | `GET /search/issues?q=author:â€¦+type:pr` | all pull requests authored by the account |
| STARS | sum of `stargazers_count` over non-fork public repos | current total |
| BEST STREAK | longest consecutive run of days with contributions | within the 12-month contribution calendar |
| Activity grid | GraphQL contribution calendar, else `github.com/users/{login}/contributions` | the public page covers public contributions only; the README comment records which source ran |
| THIS YEAR | `totalContributions` for the trailing year, as GitHub reports it | day keys follow the account timezone in `activity.timezone` |

Missing values render `â€”`; no placeholder number is ever invented.

## Image cache

Every generated PNG in the README is referenced with `?v=<content hash>`.
GitHub's image proxy stores generated images for a long time, so without the query
string a rebuilt card kept showing its old picture even after the file changed. The
hash covers the file's bytes (one hash for the five sections, one per card), so it
changes exactly when the picture changes.

Cards still need a rebuild to appear: a push in a project repository dispatches one,
the 30-minute scheduled run catches description and metadata edits (GitHub sends no
event for those), and `Run workflow` forces it immediately.

## Visual QA and known deviations

`generated/preview.png` is compared with
`references/github_profile_readme_combined_reference.png` (880x1564) after every
build. Current pixel difference, threshold 24/255:

| section | difference |
| --- | --- |
| header | 0.80% |
| stats | 0.47% |
| activity | 2.70% |
| projects heading | 3.06% |
| about | 6.51% |
| whole page | 5.32% |

About is the highest because the addendum asks for a badge row the original
`About.svg` does not contain; the card geometry, text positions and avatar are
unchanged.

The header difference is the terminal feed the owner asked for: the reference
header has a blank monitor, the generated one shows recent commit subjects inside
the same screen rect. With `monitor.enabled: false` the header matches at 0.00%.

Documented limitations, none of them silent redesigns:

- The reference SVGs outline their body and monospace text as shapes, so the
  original font names are not recoverable. Inter Regular/ExtraBold and JetBrains
  Mono are bundled and fitted to the measured ink boxes; Pixel Operator supplies
  the card titles, and the pixel headings are drawn from glyph cells lifted from
  the references.
- `About.svg` declares its meta line as monospace at 13px, but the rendered
  reference measures 221px of ink, which is the Inter 12 width. The generator
  follows the rendered reference and keeps Inter 12 there.
- Reference project thumbnails are raster artwork that is not part of repository
  metadata. Each card uses a deterministic language-coloured pixel badge instead,
  so the card geometry matches but the artwork does not.
- The About badge row is an addendum the original `About.svg` does not have. It
  is drawn between the tagline and the meta line, wrapping onto a second row when
  the list is long, so the name, tagline and avatar positions are unchanged. The
  meta line moves down to clear it. Icons come from Devicon and Simple Icons, are
  rasterised once into `assets/icons/`, and a label without an icon renders
  text-only instead of inventing a logo. Badge labels use the same Inter family as
  the other card text, not the pixel grid.
- Card descriptions come from live repository metadata, so their text differs from
  the reference copy even when wrapping and clipping behave the same.
- The reference places the second project row about 5px higher than the first.
  The generator uses one consistent card grid instead of copying that
  inconsistency.


## Troubleshooting

- `graphql unusable: â€¦` â€” no token or the token lacks `read:user`; the build
  falls back to REST and the public contribution page and says so in README.
- `warning: featured repository 'X' is missing or private; skipped` â€” fix the
  name in `config.json`; the card slot stays empty instead of faking a repo.
- `warning: no icon mapping for language 'X'` â€” add the language to
  `LANG_ICONS` in `src/sections.py` and fetch the icon with
  `python tools/fetch_icons.py`.
- Text overflowing a card â€” shorten `about.tagline`, not the layout: geometry
  in `src/layout.py` is measured from the references.
- `generated/preview.png` looks right but GitHub shows old art â€” the images are
  committed, so a stale commit means the workflow's change detection failed;
  run `workflow_dispatch` and read the job summary.
