"""Download the official Horus University logo into assets/horus_university_logo.png.

The URL is the logo used in the header of https://horus.edu.eg/ . Run once (needs internet):
    python scripts/fetch_logo.py
Nothing is redrawn or recoloured: the original file is saved byte-for-byte.
"""
import sys
import urllib.request
from pathlib import Path

LOGO_URL = "https://horus.edu.eg/wp-content/uploads/2024/06/Logo-blue.png"
TARGET = Path(__file__).resolve().parent.parent / "assets" / "horus_university_logo.png"


def main() -> int:
    TARGET.parent.mkdir(exist_ok=True)
    req = urllib.request.Request(LOGO_URL, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
    except Exception as exc:
        print(f"Could not download the logo ({exc}).\n"
              f"Save the official logo manually as: {TARGET}")
        return 1
    if not data.startswith(b"\x89PNG"):
        print("The downloaded file is not a PNG; please save the logo manually.")
        return 1
    TARGET.write_bytes(data)
    print(f"Saved {TARGET} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
