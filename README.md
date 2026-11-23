# Simple Images

A free, offline, read-only image viewer for Windows.

**Status:** initial development. No installer has been published yet. See [pull requests](https://github.com/ertanturan/sabl-image/pulls) for the viewer implementation.

## Goals

- Show JPEG, PNG, GIF, WebP, BMP, TIFF, SVG, AVIF, HEIC and other supported images.
- Decode camera RAW using a dedicated codec where available.
- Navigate adjacent images; zoom, fit, show information and play animated frames.
- Avoid editing, saving or uploading originals. Unsupported or damaged files must produce clear errors.

Support depends on the installed decoder and image contents. Not every extension or camera format can work.

## Development

Requires Python 3.12+ on Windows. From the project root use:

| Launcher | Purpose |
| --- | --- |
| \`run.cmd\` | Set up \`.venv\` and launch the app |
| \`test.cmd\` | Run full test, coverage, compile, Ruff and Pyright checks |
| \`build.cmd\` | Run checks then build an installer with PyInstaller and Inno Setup 6 |

PowerShell scripts live in \`scripts/\`. CI runs on Windows with Qt in offscreen mode.

## Distribution

The manual **Publish Windows installer** workflow increments the version, locks the release changelog, runs Windows tests and builds a versioned x64 installer plus SHA-256 checksum. It opens a release-record PR, which must be merged manually. A WinGet workflow is present but disabled until a package is approved and \`WINGET_ENABLED=true\` is configured alongside a \`WINGET_PAT\` secret.

\`manifest.json\` describes branch protection rules. Apply it in GitHub Settings; committing it does not activate it. Enable immutable releases before publishing.

See [AGENTS.md](AGENTS.md) for all code, testing, review and release rules.
