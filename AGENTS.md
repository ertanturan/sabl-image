# Simple Images Agent Instructions

## Product
- All user-facing names use **Simple Images**. Repository: \`sabl-image\`; Python package: \`sabl_images\`.
- Windows desktop viewer using Python 3.12+, PySide6, Pillow, HEIF and camera RAW decoders.
- **Viewer only.** No image modification, saving, conversion, cloud upload, accounts, ads or telemetry.
- Work offline except optional GitHub release update checks. Never upload a user's image.
- Do not promise every proprietary format can be decoded. Test formats and report decoder limitations.
- Never change the original image file; fail safely on corrupt or oversized content.

## Architecture
- Use \`src/sabl_images\`, split decoding, folder browsing, application state and UI into small services.
- Keep functions single-purpose, typed, testable and injection-friendly; apply SOLID principles.
- Keep the interface accessible, simple and responsive.

## Testing
- Read \`.agents/skills/unit-tests/SKILL.md\` **before every code change** including scripts and CI.
- Tests follow Arrange, Act, Assert with distinct phases separated by blank lines.
- Never put control flow or algorithms in unit tests or fixtures: no \`if\`, \`for\`, \`while\`, \`match\`, comprehensions, \`any\` or \`all\`.
- Use separate tests or static parametrization. Cover valid inputs, errors, boundaries and state changes.
- Test deterministic offline behavior with temporary files. Enforce **80% total package line coverage**.
- Never weaken, skip, xfail or delete meaningful failing tests to make CI green. Repair actual defects.
- Before PR: \`python -m pytest -q --cov=sabl_images --cov-report=term-missing --cov-fail-under=80\`, \`python -m compileall -q src\`, \`python -m ruff check .\`, \`python -m pyright\`.
- Run Qt tests using \`QT_QPA_PLATFORM=offscreen\`. Report executed checks and measured coverage honestly.

## Pull requests
- **Always create a PR** for feature, bugfix, docs, tests, refactor, build and CI changes.
- Use stacked PRs. Each branch starts from its predecessor and targets its parent; first targets \`master\`.
- Separate logical changes into small commits; don't mix unrelated work.
- Never merge PRs. Only the repository owner merges manually.
- PR descriptions contain \`Change type\`, \`What changed\`, \`How to test\`, \`Stack\` headings with short bullets.
- Record exact tests run, outcomes, measured coverage, base/head names and previous PR.
- After a push or rebase, check conflicts and wait for latest-head CI. Inspect failure logs and fix defects.
- \`merge-check\` must succeed before \`unit-tests\` runs. Recheck children after parent moves.
- Keep README concise, current, accurate, with verified install, run, test and build steps.

## Versioning, changelog and distribution
- The manually triggered Windows release action is the only automatic version bump.
- Keep pyproject, \`sabl_images.__version__\`, installer version synchronized.
- The four changelog sections are New features, Bugfixes, Performance improvements, Documentation.
- Maximum 100 characters per release-note bullet including \`- \`. Use \`- None.\` for empty sections.
- Edit only \`docs/changelog/current.md\`. Never change published release snapshots, tags or assets.
- Record every feature and bugfix in \`docs/changes/YYYY-MM-DD.md\` with scope, branch and tests; append.
- Never hand-edit generated \`CHANGELOG.md\`; corrections to past releases belong in the new draft.
- Release with tested Windows installer and SHA-256 checksum; open a release-record PR and never auto-merge.
- Enable immutable GitHub Releases. Import \`manifest.json\` through GitHub Settings; the file alone does not apply rules.
- Register file handlers without silently changing Windows defaults.
- Keep WinGet updates disabled until package accepted, with valid credentials.
- Future automatic updates must verify SHA-256 before installer execution; updates must not upload files.
