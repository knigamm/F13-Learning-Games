"""Make one F13 photo + SVG pair for the local reveal experiment."""

import base64
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUTPUT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from generate_svg import API_URL, MODEL, get_api_key, read_error_message, validate_svg  # noqa: E402


PROMPT = (
    "A clean textbook botanical diagram of one complete sunflower plant, viewed from the side, "
    "showing roots, stem, leaves, petals, and the flower center. Label the parts clearly and accurately. "
    "Use a friendly, polished educational illustration style, a simple pale background, and a large centered "
    "composition with enough space around the plant. This is for a child's plant-science activity."
)


def save_atomically(path, data):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)


def main():
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError("ESPRESSO_API_KEY was not found in the environment or project .env file.")

    payload = json.dumps(
        {
            "model": MODEL,
            "messages": [{"role": "user", "content": PROMPT}],
            "photo": True,
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            response_body = json.loads(response.read(30_000_000).decode("utf-8"))
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"F13 returned HTTP {error.code}: {read_error_message(error)}") from None
    except urllib.error.URLError as error:
        raise RuntimeError(f"Could not reach F13: {error.reason}") from None

    try:
        svg_text = response_body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError("F13 did not return SVG content.") from None
    if not isinstance(svg_text, str) or not svg_text.strip():
        raise RuntimeError("F13 returned an empty SVG.")
    svg_text = svg_text.strip()
    validate_svg(svg_text)
    save_atomically(OUTPUT_DIR / "sunflower.svg", (svg_text + "\n").encode("utf-8"))

    generated_image = response_body.get("generated_image")
    image = generated_image.get("image") if isinstance(generated_image, dict) else None
    image_data = image.get("b64_json") if isinstance(image, dict) else None
    if not isinstance(image_data, str) or not image_data:
        raise RuntimeError("F13 returned the SVG but no photo. The SVG is saved; photo output is best-effort, so try again.")
    try:
        png_bytes = base64.b64decode(image_data, validate=True)
    except (ValueError, base64.binascii.Error):
        raise RuntimeError("F13's generated photo was not valid base64 image data.") from None
    if not png_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("F13 returned a photo that was not a PNG.")
    save_atomically(OUTPUT_DIR / "sunflower-photo.png", png_bytes)

    print("Saved one F13 response pair:")
    print(f"  SVG:   {OUTPUT_DIR / 'sunflower.svg'}")
    print(f"  Photo: {OUTPUT_DIR / 'sunflower-photo.png'}")
    print(f"  SVG bytes: {len(svg_text.encode('utf-8')):,}; photo bytes: {len(png_bytes):,}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Photo-pair experiment failed: {error}", file=sys.stderr)
        raise SystemExit(1)
