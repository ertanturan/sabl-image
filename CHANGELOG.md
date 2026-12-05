# Changelog

# v1.0.0 (2026-12-05)

## New features
- View photos, vectors, camera RAW images and animations offline without editing files.
- Navigate images, zoom, pan, view file details and choose Windows file associations.
- Zoom from 25% to 200% with shortcuts or Ctrl+wheel; Shift+wheel scrolls horizontally.
- See installed release notes offline, with Help > What's New always available.
- Check for updates and install a checksum-verified Windows release in one click.

- Browse adjacent thumbnails, view EXIF metadata and display embedded colour profiles in sRGB.
- Rotate or flip the view, play a slideshow and reopen recent images or their folder.
- Decode JPEG XL images with a bundled decoder.

## Bugfixes
- Prevent startup update checks from interfering with manual checks.
- Use a compatible Python environment and binary JPEG XL decoder for Windows builds.
- Handle missing colour conversion results and invalid stored recent-file settings.
- Handle oversized images and close partially loaded documents on failure.

## Performance improvements
- Decode images and preload adjacent images in a background worker.

## Documentation
- Establish SABL development rules, tests, CI, Windows packaging and release workflows.
- Correct AAA skill examples and Markdown formatting in project guidance.
