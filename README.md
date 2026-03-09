# Sennet's Hole — Interactive Hiking Storyboard Map
https://sbrigham-1996.github.io/Sennetts_Hole/

An interactive web map that plots your geotagged iPhone hiking photos on switchable basemaps (topo, satellite, shaded relief, dark, and more) using **Leaflet.js** and plain HTML/CSS/JavaScript.

---

## 🗂 Project Structure

```
Sennets_Hole/
├── index.html           ← The entire app (HTML + CSS + JS in one file)
├── extract_coords.py    ← Helper script to pull GPS from iPhone photos
├── images/              ← Your hiking photos go here
│   ├── trailhead.jpg
│   ├── ridge.jpg
│   └── ...
├── README.md            ← You are here
└── .gitignore
```

---

## 🚀 Quick Start

### 1. Open the project in VS Code

```bash
cd Sennets_Hole
code .
```

### 2. Add your iPhone photos

Copy your hiking photos into the `images/` folder. iPhone 15 Pro saves in HEIC by default — you can convert to JPEG in the Photos app (Share → Save as JPEG) or keep them as HEIC (the Python script handles both).

### 3. Extract GPS coordinates

```bash
pip install Pillow pillow-heif
python3 extract_coords.py
```

This reads the EXIF GPS data from each photo and prints ready-to-paste JavaScript objects.

### 4. Update `index.html`

Open `index.html` and find the `PHOTO_DATA` array near line 175. Replace the example entries with the output from the script above, and customize the `title` and `desc` fields.

### 5. View locally

**Option A — VS Code Live Server (recommended):**
1. Install the "Live Server" extension in VS Code
2. Right-click `index.html` → "Open with Live Server"
3. The map opens in your browser at `http://127.0.0.1:5500`

**Option B — Python HTTP server:**
```bash
python3 -m http.server 8000
# Open http://localhost:8000 in your browser
```

**Option C — Just open the file:**
Double-click `index.html` — it works directly in the browser (images load from relative paths).

---

## 🧠 How the Code Works

A detailed walkthrough of every section of `index.html`:

### HTML Structure

The page has five overlay elements stacked on top of the map:

| Element | Purpose |
|---|---|
| `#map` | The Leaflet map container (fills the viewport) |
| `.header-bar` | Title bar with gradient fade — uses `pointer-events: none` so clicks pass through to the map |
| `.sidebar` | Scrollable list of photo cards; clicking one flies the map to that waypoint |
| `.filter-bar` | Bottom pill bar with basemap toggle buttons |
| `.instructions-overlay` | First-visit help screen; dismisses on click |

### CSS Highlights

- **CSS Variables (`:root`)** — Every color, font, radius, and shadow is defined once at the top. Change `--clr-accent` to retheme the entire app.
- **`position: absolute; inset: 0;`** — Makes the map fill the entire viewport without any body scroll.
- **Custom markers** — Leaflet's `divIcon` lets us use pure HTML/CSS instead of image files. The teardrop shape is a rotated `border-radius: 50% 50% 50% 0`, and the inner image is rotated back.
- **Popup overrides** — Leaflet's default popups are white; we override `.leaflet-popup-content-wrapper` to match our dark theme.

### JavaScript Walkthrough

**Section 1 — PHOTO_DATA array:**
Your waypoints. Each has `lat`/`lng` (decimal degrees), an image path, a title, and tags.

**Section 2 — Basemap tile layers:**
`L.tileLayer(url, options)` creates a raster tile layer. The URL template `{z}/{x}/{y}` tells Leaflet which tile to fetch at each zoom/position. We store six different basemaps in an object.

**Section 3 — Map initialization:**
`L.map('map', { ... })` binds Leaflet to the `#map` div. We compute the center from the average of all photo coordinates.

**Section 5 — Markers:**
For each photo, we create a `L.divIcon` (custom HTML marker), attach it with `L.marker`, and bind a popup containing the photo and description. We also draw a dashed `L.polyline` connecting all waypoints in order — the trail line.

**Section 6 — Sidebar:**
We dynamically build `.photo-card` elements and attach click listeners that call `map.flyTo()` and `marker.openPopup()`.

**Section 8 — Basemap switcher:**
Each button calls `map.removeLayer(old)` then `map.addLayer(new)` — Leaflet only allows one basemap at a time.

### Key Leaflet Concepts

| Concept | What it means |
|---|---|
| **Tile layer** | The background map, made of 256×256 pixel images loaded from a server |
| **Marker** | A point on the map; can use a default pin icon or custom HTML via `divIcon` |
| **Popup** | An info balloon that opens when you click a marker |
| **Feature group** | A collection of layers you can manipulate together (e.g., `fitBounds`) |
| **flyTo** | Animated pan + zoom to a location |

---

## 🌐 Deploy to GitHub Pages

This makes your map publicly accessible at `https://yourusername.github.io/Sennets_Hole/`.

### Step-by-step:

```bash
# 1. Initialize a Git repository
cd Sennets_Hole
git init

# 2. Add all files
git add .

# 3. Commit
git commit -m "Initial commit — Sennet's Hole hiking map"

# 4. Create a repo on GitHub (via github.com or gh CLI)
#    Name it: Sennets_Hole

# 5. Connect and push
git remote add origin https://github.com/YOUR_USERNAME/Sennets_Hole.git
git branch -M main
git push -u origin main

# 6. Enable GitHub Pages:
#    → Go to your repo on github.com
#    → Settings → Pages
#    → Source: "Deploy from a branch"
#    → Branch: main, folder: / (root)
#    → Save
#
#    Your site will be live in ~60 seconds at:
#    https://YOUR_USERNAME.github.io/Sennets_Hole/
```

### Image size tip

GitHub Pages has a soft 1 GB repo limit. If your iPhone photos are large (12 MP = ~5 MB each), consider resizing:

```bash
# Resize all JPEGs to max 1600px wide (keeps GPS EXIF intact)
# Requires ImageMagick: brew install imagemagick
mogrify -resize 1600x1600\> images/*.jpg
```

---

## 📸 Getting GPS from iPhone 15 Pro Photos

Your iPhone 15 Pro embeds precise GPS coordinates in every photo (as long as Location Services is enabled for the Camera app). Here's how to access them:

**Method 1 — Photos app (iOS):**
Open the photo → tap the **ⓘ** button → coordinates appear on the mini map.

**Method 2 — The included Python script:**
```bash
python3 extract_coords.py
```

**Method 3 — macOS Finder:**
Right-click the photo → Get Info → scroll to "More Info" → Latitude/Longitude.

**Method 4 — Online EXIF viewer:**
Upload to [exifdata.com](https://exifdata.com) or similar.

---

## 🔧 Customization Ideas

- **Add more basemaps** — Find free tile URLs at [leaflet-providers](https://leaflet-extras.github.io/leaflet-providers/preview/)
- **Draw a GPS track** — Export a `.gpx` file from a hiking app and load it with the [leaflet-gpx plugin](https://github.com/mpetazzoni/leaflet-gpx)
- **Cluster markers** — If you have 50+ photos, use [Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster)
- **Photo lightbox** — Add a full-screen image viewer on click
- **Elevation profile** — Use [leaflet-elevation](https://github.com/Raruto/leaflet-elevation) to show height along the trail

---

## License

This project is for personal/educational use. Basemap tiles are provided by OpenStreetMap, OpenTopoMap, Esri, and CartoDB under their respective licenses.
