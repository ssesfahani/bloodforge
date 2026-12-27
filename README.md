<p align="center">
  <a href="https://github.com/ssesfahani/bloodforge/raw/main/assets/bloodforge-teaser.mp4">
    <img src="assets/bloodforge-teaser.webp" alt="BloodForge Launch Teaser" width="820" />
  </a>
  <br />
  <sub><a href="https://github.com/ssesfahani/bloodforge/raw/main/assets/bloodforge-teaser.mp4">Watch full 1080p60 video with sound (MP4)</a></sub>
</p>

<h1 align="center">BloodForge</h1>

<p align="center">
  A native GPU-rendered CurseForge clone exclusively for <strong>World of Warcraft</strong> (all flavors), built in <a href="https://github.com/anomalyco/blood"><strong>Blood</strong></a> (<code>v0.0.24</code>) using <strong>Blood's <code>ui.kit</code></strong> (Win32 + Direct3D 12 + DirectWrite) and Blood's first-party <code>http</code>, <code>zip</code>, and <code>image</code> packages.
</p>

## Features
- **All WoW Flavors**: Auto-detects `_retail_`, `_forever_`, `_classic_era_`, `_classic_` (MoP), `_anniversary_` (TBC), `_titan_` (Wrath Titan Reforged), Cataclysm, Wrath, PTR/Beta, and custom `_..._` folders with Battle.net-style flavor crests.
- **Exact CurseForge Fingerprinting & Update Matching**: `.toc`/`.xml`-traversed MurmurHash2 (seed = `1`) fingerprinting, strict release-channel filtering, and normalized version comparison.
- **Pure-Blood Networking, Archives & Icons**:
  - `pkg/http` (TLS 1.3) for live CurseForge Core API v1 search, update checks, and version lists.
  - `pkg/zip` for CRC-32 & zip-slip validated addon installation and clean uninstalls.
  - `pkg/image` + `ui.Window.upload_image` for real CurseForge addon icons with pre-decoded 64×64 raw RGBA disk caching in `%APPDATA%\bloodforge\icons\`.
- **Accountless One-Click Import / Export**: Export your active WoW flavor's addon list as a compact `BF1:...` share code (copied straight to your clipboard) or a `.bloodpack` file, and import a friend's pack in one click with live preview and automatic skip-installed detection—no account or cloud login required.
- **Startup & Automation**: Optional Windows startup registration (`HKCU\...\Run`) and auto-update all addons on launch (both off by default).
- **Config & Cache**: Stored in `%APPDATA%\bloodforge\config.json` (CurseForge API key, WoW root directory, release channel, and startup preferences).

## CurseForge API Key Setup
BloodForge uses the official CurseForge Core API (free for personal use). To generate your own key:

1. Go to the [CurseForge Developer Console — API Keys](https://console.curseforge.com/#/api-keys) and sign in (create a free organization/account if prompted).
2. Copy your generated API key (`$2a$10$...`).
3. Open **BloodForge** → **Settings** (bottom-left cog), paste the key into **CurseForge Core API Key (x-api-key)**, and click **Save & Re-scan WoW**.

*(You can also set `BLOODFORGE_API_KEY` or `CURSEFORGE_API_KEY` as an environment variable.)*

## Build & Run
```powershell
cd C:\Users\ssesf\.gemini\antigravity\scratch\bloodforge
blood check --all-errors
blood build bloodforge.main -o bloodforge.exe
.\bloodforge.exe
```
