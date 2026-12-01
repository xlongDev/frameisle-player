<div align="right">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</div>

<p align="center">
  <img src="Design/AppIcon/Frameisle-DisplayRounded-1024.png" width="96" height="96" alt="Frameisle app icon">
</p>

<h1 align="center">Frameisle Player</h1>

<p align="center">
  <img src="https://img.shields.io/badge/macOS-14%2B-blue" alt="macOS 14 or later">
  <img src="https://img.shields.io/badge/Apple%20silicon-arm64-blue" alt="Apple silicon only">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license"></a>
</p>

<p align="center">
  A native macOS player for smooth motion, local subtitles, and files that other players give up on.
</p>

[Releases](https://github.com/xlongDev/frameisle-player/releases) ·
[Build from source](#build-from-source) ·
[Repository layout](REPOSITORY_LAYOUT.md) ·
[Privacy](PRIVACY.md)

## Overview

Frameisle Player is a lightweight, native video player for modern macOS and
Apple silicon. It combines a self-contained FFmpeg playback core with Metal
rendering and Mac system services for subtitles, HDR, and frame interpolation.

Frameisle is a derivative of the MIT-licensed
[Khua Player](https://github.com/nake13/khuaplayer) project and keeps the
upstream attribution. The bundled app is named `Frameisle`, and the About panel
shows `Frameisle Player`.

> [!NOTE]
> Apple silicon is required. Intel Macs are not supported, and iPhone/iPad
> support is planned but not yet shipped.

## Highlights

### Playback

- Broad format support: MKV, MP4, MOV, WebM, AVI, MPEG-TS, FLV, WMV, common
  audio formats, and additional raw and professional video formats.
- Hardware decoding where available, with a bundled software fallback that
  removes the need for external codec packs.
- Best-effort playback recovery for damaged or partially downloaded MKV, MP4,
  and MPEG-TS files, with problem areas marked on the timeline. The original
  file is never modified.
- Resume positions, frame stepping, screenshots, independent playback windows,
  and per-format default-player setup.

### Subtitles

- Switch embedded subtitle tracks from **Subtitle → Subtitle Tracks**, including
  text subtitles and bitmap formats (PGS, DVD, DVB, and XSUB).
- Discover external subtitle files next to the video and rank them by language.
- Generate subtitles from local audio and translate generated or existing text
  subtitles on device with macOS 26 or later. Results can be saved as SRT.
- No subtitle search or download service is built in.

> [!NOTE]
> Subtitle generation and translation use Apple's on-device speech and
> translation services. macOS may download a language model on first use.

### Motion and display

- Motion+ adaptive frame interpolation on supported Macs. Hold **C** to compare
  the enhanced video with the original.
- Hold **Space** for Turbo playback with pitch-preserving audio, then release
  to return to normal speed.
- HDR playback, tone mapping on SDR displays, and Brightness+ on compatible
  displays.
- Particle Star Trail, Liquid, and Classic timeline styles.

### Mac integration

- Preview supported videos directly in Finder with **Space**, including MKV.
- Native 5.1 and 7.1 multichannel audio output on supported devices.
- An interface available in 17 languages.
- No account, ads, or playback analytics. Media and playback history stay on
  the Mac.

## Requirements

| Feature | Requirement |
| --- | --- |
| Basic playback and Quick Look | Apple silicon Mac running macOS 14 or later |
| Motion+ frame interpolation | macOS 26 and a Mac supporting system frame-rate conversion |
| Subtitle generation and translation | macOS 26; language availability depends on macOS and may require a one-time system language-model download |
| Brightness+ | Compatible display with extended brightness headroom |
| Build from source | Xcode with the macOS 26.4 SDK or later, Homebrew, and Apple silicon |

## Build from source

Install the build tools once:

```bash
brew install xcodegen meson ninja cmake pkg-config
```

If `xcrun metal` is unavailable, install Xcode's Metal toolchain:

```bash
xcodebuild -downloadComponent MetalToolchain
```

Then build from the repository root:

```bash
./Apps/Mac/Scripts/build.sh          # Debug
./Apps/Mac/Scripts/build.sh Release  # optimized local build
```

> [!IMPORTANT]
> Edit [`Apps/Mac/project.yml`](Apps/Mac/project.yml), not the generated
> `Apps/Mac/Frameisle.xcodeproj`. The root `Scripts/build.sh` remains a
> compatibility entry point with the same arguments and environment settings.

The first build downloads checksum-pinned dependency sources, builds them with
the macOS SDK toolchain, generates the Xcode project, packages the runtime
libraries, signs the app ad hoc, and verifies its Mach-O dependency closure.
Subsequent builds reuse validated dependency stamps.

Run the app, optionally opening a local media file through a macOS document-open
event:

```bash
./Scripts/run.sh
./Scripts/run.sh /path/to/video.mkv
```

Build products are written to
`.build/Build/Products/<configuration>/Frameisle.app`. Release builds also
deploy the verified app to `Frameisle.app` at the repository root; Debug builds
leave that copy unchanged. Both locations are ignored by Git. Local Release
builds are ad-hoc signed and are not distribution-ready artifacts.

Before opening a pull request:

```bash
./Scripts/check_public_repo.sh
python3 Scripts/l10n.py check --full
```

## Project structure

```text
Apps/Mac/                 App target, AppKit UI, Quick Look extension, resources
Modules/MediaCore/        Demuxer, codecs, subtitle rendering, Metal playback
Modules/Captions/         Caption models, scheduling, speech, and translation
Modules/VideoEnhancement/ Motion+ planning and lazy Metal kernels
Platform/macOS/           Mac audio and rendering implementations
Scripts/                  Dependency recipes, build and verification tools
Design/AppIcon/           Editable icon source and static app exports
```

The repository contains the shipping application source and the reproducible
build and packaging recipes. Large media fixtures, benchmark suites, generated
Xcode projects, dependency build trees, and caches are intentionally excluded.
See [REPOSITORY_LAYOUT.md](REPOSITORY_LAYOUT.md) for source ownership and build
entry points.

## Distribution

Local `Debug` and `Release` builds are ad-hoc signed. The scripts in `Scripts/`
separately produce Developer ID, notarized DMGs and App Store archives; release
identity, version, build number, and Apple Developer Team values must be
supplied explicitly. Release apps, DMGs, ZIPs, archives, and symbols stay out of
Git history. See [RELEASING.md](RELEASING.md) for the full workflows.

Frameisle uses its own `io.github.xlongdev.frameisle.*` identifier family for
the app, Quick Look extension, and helper frameworks. The upstream
`app.khuaplayer.*` identifiers are not reused, so preferences from Khua builds
are not carried over. Sparkle is compiled only into direct-distribution builds
and stays inactive unless both `FRAMEISLE_SPARKLE_FEED_URL` and
`FRAMEISLE_SPARKLE_PUBLIC_ED_KEY` are supplied; App Store builds exclude it
entirely.

> [!NOTE]
> A packaged release carries its own playback runtime. Homebrew and codec packs
> are only needed when building from source.

## Further reading

- [Repository layout](REPOSITORY_LAYOUT.md) — source ownership and build entry points
- [Releasing](RELEASING.md) — signing, notarization, App Store, and update channels
- [Privacy policy](PRIVACY.md) — what the app does and does not collect
- [Third-party notices](THIRD_PARTY_NOTICES.md) — bundled dependencies and license texts
- [Contributing](CONTRIBUTING.md) — repository conventions and verification commands
- [Changelog](CHANGELOG.md) — public release history
- [Security policy](SECURITY.md) — reporting security issues
