"""Image upload hardening: decode with Pillow, reject unusual formats and huge images, re-encode (drops EXIF/metadata)."""
import io

from PIL import Image

MAX_PIXELS = 25_000_000   # decompression-bomb guard
MAX_SIDE = 2000           # downscale before sending to the vision model
Image.MAX_IMAGE_PIXELS = MAX_PIXELS
FORMATS = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}


def sanitize_image(raw, max_side=MAX_SIDE, quality=88):
    """Return (clean_bytes, mime) or None if the file is not a safe PNG/JPEG/WebP image."""
    try:
        img = Image.open(io.BytesIO(raw))
        if img.format not in FORMATS or img.width * img.height > MAX_PIXELS:
            return None
        img.load()
        if max(img.size) > max_side:
            img.thumbnail((max_side, max_side))
        out = io.BytesIO()
        img.convert("RGB").save(out, "JPEG", quality=quality)
        return out.getvalue(), "image/jpeg"
    except Exception:
        return None
