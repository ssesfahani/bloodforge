# WoWForge (Blood Edition)

A native GPU-rendered CurseForge clone exclusively for **World of Warcraft** (all flavors), rewritten in [**Blood**](https://github.com/anomalyco/blood) (`v0.0.24`) using **Blood's `ui.kit`** (Win32 + Direct3D 12 + DirectWrite) and Blood's first-party `http`, `zip`, and `image` packages.

## Features
- **All WoW Flavors**: Auto-detects `_retail_`, `_forever_`, `_classic_era_`, `_classic_` (MoP), `_anniversary_` (TBC), `_titan_` (Wrath Titan Reforged), Cataclysm, Wrath, PTR/Beta, and custom `_..._` folders.
- **Exact CurseForge Fingerprinting & Update Matching**: `.toc`/`.xml`-traversed MurmurHash2 (seed = `1`) fingerprinting, strict release-channel filtering, and normalized version comparison.
- **Pure-Blood Networking, Archives & Icons**:
  - `pkg/http` (TLS 1.3) for live CurseForge Core API v1 search, update checks, and version lists.
  - `pkg/zip` for CRC-32 & zip-slip validated addon installation and clean uninstalls.
  - `pkg/image` + `ui.Window.upload_image` for real CurseForge addon icons (disk-cached in `%APPDATA%\wowforge\icons\`).
- **Shared Config**: Automatically loads your existing `%APPDATA%\wowforge\config.json` (CurseForge API key & WoW root directory).

## Build & Run
```powershell
cd C:\Users\ssesf\.gemini\antigravity\scratch\wowforge-blood
blood test
blood build wowforge.main -o wowforge-blood.exe
.\wowforge-blood.exe
```
