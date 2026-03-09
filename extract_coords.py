#!/usr/bin/env python3
"""
extract_coords.py — Pull GPS coordinates from iPhone 15 Pro photos.

WHAT THIS DOES:
  Reads every .jpg / .jpeg / .heic image in the images/ folder,
  extracts the EXIF GPS tags that your iPhone embeds automatically,
  and prints out a ready-to-paste JavaScript object for each photo.

USAGE:
  1. Put your iPhone photos in the images/ folder
  2. Run:  python3 extract_coords.py
  3. Copy the output and paste it into the PHOTO_DATA array in index.html

REQUIREMENTS:
  pip install Pillow          (for JPEG/PNG)
  pip install pillow-heif     (for HEIC — iPhone's native format)

HOW iPHONE GPS EXIF WORKS:
  Your iPhone 15 Pro records GPS coordinates in every photo as EXIF
  metadata (unless you've disabled Location Services for Camera).
  The data is stored in degrees/minutes/seconds format, which we
  convert to decimal degrees (the format Leaflet expects).
"""

import os
import sys
from pathlib import Path

def get_decimal_coords(gps_info):
    """
    Convert EXIF GPS data from degrees/minutes/seconds to decimal degrees.

    EXIF stores coordinates as tuples of rationals:
      GPSLatitude:  ((36, 1), (34, 1), (4099, 100))  → 36° 34' 40.99"
      GPSLongitude: ((82, 1), (33, 1), (3201, 100))  → 82° 33' 32.01"

    The formula is:  decimal = degrees + minutes/60 + seconds/3600
    Then we apply N/S and E/W reference to determine the sign.
    """
    def dms_to_decimal(dms_tuple, ref):
        # Handle both IFDRational and plain tuple formats
        try:
            degrees = float(dms_tuple[0])
            minutes = float(dms_tuple[1])
            seconds = float(dms_tuple[2])
        except (TypeError, IndexError):
            return None

        decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)

        # Southern latitudes and Western longitudes are negative
        if ref in ('S', 'W'):
            decimal = -decimal

        return decimal

    # EXIF GPS tag IDs:
    #   1 = GPSLatitudeRef (N/S)
    #   2 = GPSLatitude
    #   3 = GPSLongitudeRef (E/W)
    #   4 = GPSLongitude
    lat_ref = gps_info.get(1, 'N')
    lat_dms = gps_info.get(2)
    lng_ref = gps_info.get(3, 'W')
    lng_dms = gps_info.get(4)

    if not lat_dms or not lng_dms:
        return None, None

    lat = dms_to_decimal(lat_dms, lat_ref)
    lng = dms_to_decimal(lng_dms, lng_ref)

    return lat, lng


def process_image(filepath):
    """
    Open an image file and extract its GPS coordinates.
    Supports JPEG, PNG, and HEIC (with pillow-heif installed).
    """
    ext = filepath.suffix.lower()

    try:
        if ext in ('.heic', '.heif'):
            # iPhone 15 Pro saves in HEIC by default
            try:
                from pillow_heif import register_heif_opener
                register_heif_opener()
            except ImportError:
                print(f"  ⚠ Skipping {filepath.name} — install pillow-heif: pip install pillow-heif")
                return None

        from PIL import Image
        from PIL.ExifTags import GPSTAGS

        img = Image.open(filepath)
        exif_data = img._getexif()

        if not exif_data:
            return None

        # Tag 34853 is the GPSInfo tag
        gps_info = exif_data.get(34853)
        if not gps_info:
            return None

        lat, lng = get_decimal_coords(gps_info)
        if lat is None or lng is None:
            return None

        return {
            'filename': filepath.name,
            'lat': round(lat, 6),
            'lng': round(lng, 6)
        }

    except Exception as e:
        print(f"  ⚠ Error reading {filepath.name}: {e}")
        return None


def main():
    images_dir = Path(__file__).parent / 'images'

    if not images_dir.exists():
        print("❌ No 'images/' folder found. Create it and add your photos.")
        sys.exit(1)

    # Supported extensions
    extensions = {'.jpg', '.jpeg', '.png', '.heic', '.heif'}
    image_files = sorted(
        f for f in images_dir.iterdir()
        if f.suffix.lower() in extensions
    )

    if not image_files:
        print("❌ No image files found in images/. Add your iPhone photos there.")
        sys.exit(1)

    print(f"\n📍 Found {len(image_files)} images. Extracting GPS data...\n")

    results = []
    for i, filepath in enumerate(image_files, 1):
        result = process_image(filepath)
        if result:
            results.append(result)
            print(f"  ✅ {result['filename']:30s}  →  {result['lat']}, {result['lng']}")
        else:
            print(f"  ❌ {filepath.name:30s}  →  No GPS data found")

    # Print ready-to-paste JS
    if results:
        print("\n" + "=" * 60)
        print("📋 PASTE THIS INTO THE PHOTO_DATA ARRAY IN index.html:")
        print("=" * 60 + "\n")

        for i, r in enumerate(results, 1):
            name = Path(r['filename']).stem.replace('_', ' ').replace('-', ' ').title()
            print(f"""  {{
    id: {i},
    title: "{name}",
    desc: "Add your description here.",
    lat: {r['lat']},
    lng: {r['lng']},
    image: "images/{r['filename']}",
    tags: ["scenic"]
  }},""")

    print(f"\n✨ Done — {len(results)}/{len(image_files)} photos had GPS coordinates.\n")


if __name__ == '__main__':
    main()
