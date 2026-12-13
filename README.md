# ILMO — Islamic Knowledge Without Distraction

> *In the name of Allah, the Most Merciful, the Especially Merciful.*  
> **A humble, distraction-free web portal and mobile app built to make beneficial Islamic lectures, Quran recitations, and reminders easier to access.**

[![Download Android APK](https://img.shields.io/badge/Download-Android%20APK%20(v1)-10B981?style=for-the-badge&logo=android&logoColor=white)](https://github.com/Siddiq2772/ilmo/releases/tag/v1)
[![GitHub Release](https://img.shields.io/github/v/release/Siddiq2772/ilmo?style=for-the-badge&color=059669)](https://github.com/Siddiq2772/ilmo/releases/tag/v1)

---

## Why ILMO Exists

Conventional video platforms make it easy to lose focus—even when we open them with the intention of seeking beneficial knowledge. **ILMO** is a modest attempt to offer a quieter, ad-free space focused solely on Islamic learning, free from algorithmic rabbit holes, autoplay distractions, and unrelated recommendations.

We do not claim perfection; this library is continuously refined to keep only beneficial, knowledge-focused channels and remove unrelated or distracting content.

---

## Mobile App (Android APK)

You can download the standalone Android APK from GitHub Releases:

- **[Download ILMO v1 Android APK](https://github.com/Siddiq2772/ilmo/releases/tag/v1)**

### Installing on Android
1. Download the APK from the link above.
2. Open the file from your notification tray or Downloads folder.
3. If prompted, allow **Install unknown apps** for your browser.
4. Tap **Install**.

---

## Key Features

- **1,000+ Curated Channels:** Scholars, institutes, and educators organized across 9 Islamic topic categories.
- **40,000+ Videos:** Quran & Tafseer, Lectures & Islamic Studies, Reminders & Spirituality, Islamic History, Dawah, and more.
- **Fast Progressive Loading:** Video metadata is split by category and loaded from smallest to largest (`data/cat_*.js`), with full descriptions loaded last in the background (`data/descriptions.js`), keeping initial page load lightweight even on slower mobile connections.
- **Distraction-Free Theater Mode:** Videos play in a clean overlay without external recommendations, comment sections, or autoplay traps.
- **PWA & Offline-Ready Caching:** Installable on Android, iOS, Windows, macOS, and ChromeOS, with a Service Worker (`sw.js`) that uses **Network-First** caching for data chunks so users receive updates automatically when online while keeping offline fallback.
- **Adaptive Light & Dark Themes:** Respects system color preferences (`prefers-color-scheme`) with a manual toggle.
- **Zero-Dependency Frontend:** Built with plain HTML5, CSS3, and vanilla JavaScript.

---

## Quick Start

### Running Locally
- **Via Local HTTP Server (Recommended):**
  ```powershell
  # Using Python
  python -m http.server 8000

  # Or using Node.js
  npx serve .
  ```
  Then open `http://localhost:8000` in your browser.

- **Direct File Opening:**
  You can also open `index.html` directly in your browser (`file:///`). All data chunks are packaged as `.js` files so the app works offline and without a server.

---

## Scripts & Automation

Management scripts and Windows launchers live in [`scripts/`](scripts/):

### 1. Rebuild Website Data Chunks (`scripts/build_chunks.py`)
Generates the progressive-loading category files (`data/cat_*.js`), `data/descriptions.js`, and `data/manifest.js` from `videos.json`.
```powershell
python scripts/build_chunks.py
```

### 2. Scrape New Videos (`scripts/scrape_new_videos.js`)
Fetches the latest videos from channels in `channels.json` via official YouTube Atom RSS feeds (no API key required), deduplicates against `videos.json`, and rebuilds `data/` chunks automatically.
```powershell
# Interactive launcher (Windows)
scripts\scrape_new_videos.bat

# Scrape all channels
node scripts/scrape_new_videos.js --all

# Scrape a specific channel
node scripts/scrape_new_videos.js "Mufti Menk"
node scripts/scrape_new_videos.js @yaqeeninstitute
```

### 3. Add a Channel (`scripts/add_channel.js`)
Resolves a YouTube channel, assigns a category, imports its recent videos, and synchronizes `channels.json`, `videos.json`, `videos.js`, `data/`, and `datasets/`.
```powershell
scripts\add_channel.bat
# or
node scripts/add_channel.js "https://www.youtube.com/@yaqeeninstitute"
node scripts/add_channel.js @yaqeeninstitute
node scripts/add_channel.js UC_CHANNEL_ID
```

### 4. Remove a Channel & Its Videos (`scripts/remove_channel.js`)
Removes a channel and all of its videos across `channels.json`, `videos.json`, `videos.js`, `data/`, and `datasets/`.
```powershell
scripts\remove_channel.bat
# or
node scripts/remove_channel.js -y "Channel Name"
node scripts/remove_channel.js -y UC_CHANNEL_ID
```

### 5. GitHub Actions Workflows
Automated workflows in [`.github/workflows/`](.github/workflows/) support:
- **Weekly Feed Ingestion** (`weekly_feed_update.yml`) — Runs every Sunday at 00:00 UTC.
- **Add Channel** (`add_channel.yml`) — Manual trigger from the Actions tab.
- **Remove Channel** (`remove_channel.yml`) — Manual trigger from the Actions tab.

---

## Project Structure

```text
islamicvideos/
├── index.html                  # Main web application
├── manifest.json               # PWA manifest
├── sw.js                       # Service Worker (Network-First for data chunks)
├── channels.json               # Curated channel list & metadata
├── videos.json                 # Master video database
├── videos.js                   # Legacy single-file bundle
│
├── css/
│   └── styles.css              # Theme tokens, layout, and component styles
├── js/
│   └── app.js                  # UI state, progressive loader, search, and player
├── icons/                      # PWA icons (192px, 512px, maskable, SVG)
├── data/                       # Progressive chunks generated by build_chunks.py
│   ├── manifest.js             # Load order (smallest -> largest)
│   ├── cat_*.js                # Per-category video lists (without descriptions)
│   └── descriptions.js         # Video descriptions map loaded last
│
├── scripts/                    # Node, Python, and .bat maintenance tools
├── datasets/                   # Extended channel directories, CSVs, and ID lists
├── plans/                      # Architecture and planning notes
└── .github/workflows/          # Automated GitHub Actions pipelines
```

---

## Acknowledgments

All credit and benefit belong to Allah alone. Every lecture, recitation, and reminder belongs to its respective scholars, teachers, and creators on YouTube—may Allah reward them abundantly for sharing knowledge. Any mistakes or oversights in curation or code are entirely ours, and feedback or corrections are always welcome.


## ko-fi
[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/D6L120QPE4)
