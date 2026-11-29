# Simple Images

**Simple Images** is a free, offline, read-only image viewer for Windows.

## Features

- Opens many image formats using Pillow, Qt, HEIF and camera RAW decoders.
- Common formats: PNG, JPEG, GIF, WebP, BMP, TIFF, ICO, SVG/SVGZ, AVIF, HEIC/HEIF, JPEG XL.
- Additional formats: PSD, TGA, DDS, JPEG 2000, PNM and camera RAW variants where supported.
- Left/Right to navigate adjacent images in natural filename order; wraps at folder ends.
- Fit to window (`F`), actual size (`Ctrl+0`), zoom, Ctrl+mouse wheel and drag to pan.
- Fullscreen (`F11`), EXIF orientation, transparency checkerboard, animations and multi-frame navigation.
- File information with available EXIF details, embedded ICC colour conversion to sRGB, drag and drop, Windows file associations and show in Explorer.
- Background image loading, adjacent thumbnail previews and bounded in-memory preloading.
- Display-only rotation and horizontal flipping, three-second slideshow and recent images/folder.
- **Help > What's New** loads the installed version's release notes offline, even without an image open.
- **Updates:** optional daily GitHub release checks, persistent notice and Help > Check for Updates.
- **Update now** downloads a SHA-256 verified installer and relaunches the installed Windows app.
- **View on GitHub** remains available. Running from source can view releases but cannot auto-install.
- Never edits, converts or saves originals. No accounts, upload, subscriptions or telemetry.

**Format support is codec-dependent**, not a promise for every possible image extension. RAW support varies by camera, and Windows image plugins can vary by environment. Unknown or damaged files show an error. Images exceeding 100 megapixels and SVG data exceeding 16 MB are rejected.

## Install and run

Requires Python 3.12+ on Windows to run from source. Download a Windows installer from [Releases](https://github.com/ertanturan/sabl-image/releases) once published.

| Launcher | Purpose |
| --- | --- |
| `run.cmd` | Create or reuse `.venv`, install dependencies, launch the app |
| `test.cmd` | Run tests, coverage, compile, Ruff and Pyright |
| `build.cmd` | Run checks and build an installer using PyInstaller and Inno Setup 6 |

Python entry point: `simple-images`. Scripts also have PowerShell equivalents in `scripts/`.

The Windows installer registers image handlers but does not change the default image viewer. Use **File > Set as default image viewer** to open Windows Default Apps.

## Release process

The manual **Publish Windows installer** workflow bumps the version, freezes its changelog, verifies the Windows build and publishes installer plus SHA-256 checksum. It opens a release-record PR for manual merging. WinGet automation stays disabled until the package is approved and `WINGET_ENABLED=true` is configured with `WINGET_PAT`. See [WinGet publishing](docs/plans/winget-publishing.md). The source repository must be public before the release workflow can succeed.

Import `manifest.json` as a repository ruleset in GitHub Settings and enable immutable releases before publishing. The JSON file does not activate protection on its own.

See [AGENTS.md](AGENTS.md) for code, tests, CI, PR and release rules.
