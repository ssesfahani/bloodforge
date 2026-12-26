# BloodForge

A native GPU-rendered CurseForge clone exclusively for **World of Warcraft** (all flavors), built in [**Blood**](https://github.com/anomalyco/blood) (`v0.0.24`) using **Blood's `ui.kit`** (Win32 + Direct3D 12 + DirectWrite) and Blood's first-party `http`, `zip`, and `image` packages.

## Features
- **All WoW Flavors**: Auto-detects `_retail_`, `_forever_`, `_classic_era_`, `_classic_` (MoP), `_anniversary_` (TBC), `_titan_` (Wrath Titan Reforged), Cataclysm, Wrath, PTR/Beta, and custom `_..._` folders with Battle.net-style flavor crests.
- **Exact CurseForge Fingerprinting & Update Matching**: `.toc`/`.xml`-traversed MurmurHash2 (seed = `1`) fingerprinting, strict release-channel filtering, and normalized version comparison.
- **Pure-Blood Networking, Archives & Icons**:
  - `pkg/http` (TLS 1.3) for live CurseForge Core API v1 search, update checks, and version lists.
  - `pkg/zip` for CRC-32 & zip-slip validated addon installation and clean uninstalls.
  - `pkg/image` + `ui.Window.upload_image` for real CurseForge addon icons with pre-decoded 64×64 raw RGBA disk caching in `%APPDATA%\bloodforge\icons\`.
- **Startup & Automation**: Optional Windows startup registration (`HKCU\...\Run`) and auto-update all addons on launch (both off by default).
- **Config & Cache**: Stored in `%APPDATA%\bloodforge\config.json` (CurseForge API key, WoW root directory, release channel, and startup preferences).

## Build & Run
```powershell
cd C:\Users\ssesf\.gemini\antigravity\scratch\bloodforge
blood check --all-errors
blood build bloodforge.main -o bloodforge.exe
.\bloodforge.exe
```
