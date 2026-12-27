"""One-time download of the exact archived public document. No runtime downloads."""

import hashlib
from urllib.request import urlopen
from examguard.document import SOURCE, DEMO, DIGEST

if __name__ == "__main__":
    if DEMO.exists():
        data = DEMO.read_bytes()
    else:
        print("Downloading the 44-page R2012 curriculum from SAKEC...")
        with urlopen(SOURCE, timeout=40) as response:
            data = response.read(2_000_000)
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise SystemExit("Source changed. Use Open PDF for custom files. See README for details.")
    DEMO.parent.mkdir(exist_ok=True)
    DEMO.write_bytes(data)
    print("Verified 44-page syllabus ready.")
