# Versioned changelog

- `docs/changelog/current.md` is the editable release draft.
- Release snapshots live at `docs/changelog/releases/vX.Y.Z.md` and must never be edited after publication.
- `CHANGELOG.md` is generated, not hand-maintained.
- Keep exactly four sections in order: New features, Bugfixes, Performance improvements, Documentation.
- Limit each bullet to 100 characters including its prefix.
- Only the manual Windows installer workflow increments versions and freezes release notes.
- Release workflow opens a version-record PR for the owner to merge manually.
