<p align="center">
  <a href="https://github.com/ssesfahani/bloodforge/raw/main/assets/bloodforge-teaser.mp4">
    <img src="assets/bloodforge-teaser.webp" alt="BloodForge Launch Teaser" width="820" />
  </a>
</p>

<h1 align="center">BloodForge</h1>

<p align="center">
  <strong>The fast, ad-free World of Warcraft addon manager.</strong><br />
  No Electron. No Overwolf. No subscriptions. Just your addons.
</p>

---

## Why BloodForge?

Your WoW addon manager shouldn't feel like a second web browser running in the background. BloodForge is a lightweight native Windows & macOS app built from scratch to do one thing well: keep your addons up to date and get out of your way.

| | **BloodForge** | **CurseForge** |
| :--- | :--- | :--- |
| **Cold Start** | **< 0.1 seconds** (instant) | 5–10 seconds |
| **Memory Usage** | **~100 MB RAM** | 600 MB–1 GB RAM |
| **App Size** | **~4.5 MB** (single file) | 350+ MB install |
| **Ads & Banners** | **Zero** | Video ads & sponsored sidebar |
| **Price** | **Free forever** | Subscription to hide ads |
| **Background Apps** | **None** | Overwolf runtime |

---

## Built for Players

- **Zero Ads. Free Forever.** — No video ads, no sponsored sidebars, no "Go Premium" nags, and no Overwolf bloat.
- **100% Local & Private** — No account required, no telemetry, and no background services. BloodForge stores everything locally on your PC and only ever connects to **CurseForge** (to search and download addons) and **GitHub** (for one-click self-updates).
- **Every Version of World of Warcraft** — Automatically finds your Retail, Classic Era, Anniversary, MoP Classic, Wrath, Cataclysm, PTR/Beta, and custom WoW folders.
- **One-Click Updates** — Detects all your installed addons automatically, checks for updates, lets you switch versions, or update everything at once.
- **Open Source** — Every line of code is public and inspectable.

---

## Getting Started

1. Download the latest **`bloodforge.exe`** (Windows) or **`bloodforge-macos-arm64`** (macOS Apple Silicon) from [Releases](https://github.com/ssesfahani/bloodforge/releases) and run it — no installer needed.
2. Get a free personal CurseForge API key (takes ~30 seconds):
   - Visit the [CurseForge Developer Console](https://console.curseforge.com/#/api-keys) and sign in.
   - Create a free API key and copy it.
3. Open **BloodForge → Settings** (bottom-left gear icon), paste your key, and click **Save & Re-scan WoW**.

Your WoW installations and addons will appear immediately.

> [!NOTE]
> **SmartScreen / Gatekeeper warning:** Because BloodForge is a free, open-source app and isn't code-signed yet:
> - **Windows:** Click **More info → Run anyway** if Windows shows *"Windows protected your PC"*.
> - **macOS:** Make it executable and remove the quarantine flag: `chmod +x bloodforge-macos-arm64 && xattr -d com.apple.quarantine bloodforge-macos-arm64`
>
> You can verify your download against `SHA256SUMS.txt` on the [Releases](https://github.com/ssesfahani/bloodforge/releases) page:
> ```powershell
> Get-FileHash .\bloodforge.exe -Algorithm SHA256
> ```

---

<details>
<summary><strong>For Developers: Building from Source</strong></summary>

BloodForge is written in [Blood](https://github.com/anomalyco/blood) (`v0.0.24`) using native Win32/Direct3D 12 on Windows and AppKit/Metal on macOS.

```powershell
blood check --all-errors
blood build bloodforge.main -o bloodforge.exe
.\bloodforge.exe
```

You can also set `BLOODFORGE_API_KEY` or `CURSEFORGE_API_KEY` as an environment variable instead of entering it in Settings. Config and cached addon icons live in `%APPDATA%\bloodforge\`.

</details>
