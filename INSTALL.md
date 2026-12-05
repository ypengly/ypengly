# Install guide (not part of the profile itself)

## 1. Where files go
Your profile README lives in a repo named exactly like your username: `ypengly/ypengly` (public).

```
ypengly/ypengly
├── README.md            <- replace the old one
└── assets/              <- copy the whole folder (17 files)
    ├── hero.svg  fox-walk.gif  typing.svg  progress.svg
    ├── exploring.svg  terminal.svg  space.svg  footer.svg  divider.svg
    └── project-cafe / hotel / foundations / tasks / qr / signature / archive / wedding .svg
```
Do NOT copy `INSTALL.md` or `tools/` unless you want them public. The README uses relative paths (`assets/...`), so it works on any default branch name.
Upload via GitHub web UI: Add file > Upload files (drag README.md and the assets folder), then Commit.
Animated SVGs are cached by GitHub's image proxy; if an edit does not show, wait a few minutes or rename the file.

## 2. External dependencies (everything else is local)
- img.shields.io (static badges: location, languages, project tech, contact buttons)
- skillicons.dev (two skill icon strips)
No other third-party services, no scripts, no fonts loaded.

## 3. Editing the animations
`tools/gen_svg.py` regenerates all SVGs, `tools/gen_fox.py` regenerates the fox GIF (needs Python + Pillow). Both write into `../assets`.
Text lines (typing, terminal, footer, "Currently Exploring") are plain strings near the top of each function.

## 4. Verification status
- Local: all 17 referenced assets exist; every SVG is well-formed XML with no scripts, no external references; README has zero "Sinch" mentions; GIF is 960x130, 64 frames, about 97 KB, loops forever.
- Visual: frames of every SVG and the GIF were rendered and inspected in headless Chromium.
- Live links fetched OK: QR_code_coverter, Digital-signature-creator, Bac-II-English-Exam-Archive, wedding-gift-tracker.
- NOT verified (network was unavailable from the build sandbox / not fetchable): shields.io and skillicons.dev responses, Portfolio, LinkedIn, Telegram. These are the same URL patterns as your original README, except the new "BUILT WITH" badge and the added TypeScript icon.
