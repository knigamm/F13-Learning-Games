import json
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path


API_URL = "https://ls-espresso-openai-yezmxbhcwq-ew.a.run.app/v1/chat/completions"
MODEL = "espresso"
ENV_PATH = Path(__file__).resolve().parent / ".env"
OUTPUT_PATH = Path(__file__).resolve().parent / "artifacts" / "boiling-water-lab.svg"
MAX_SVG_BYTES = 5_000_000
PROMPT = (
    "Draw a colorful, polished 2D cartoon scene for a children's science game, "
    "not a diagram. In a bright, cheerful laboratory, a young scientist stands "
    "beside a large kettle on a red hot plate. Show water bubbling inside the "
    "kettle, several obvious curls of steam rising from its spout, and a separate "
    "thermometer beside it with the red column near 100°C. Include a simple lab "
    "bench, a window, and a couple of colorful beakers in the background. Make "
    "the kettle, steam, and thermometer large and easy to see. Use saturated "
    "blue, teal, yellow, and red; rounded shapes; friendly proportions; and clean "
    "bold outlines. Compose this as one complete, uncluttered scene. Do not add "
    "any words, labels, callout lines, leader lines, arrows, or annotations. "
    "Do not use grayscale or a muted palette."
)


def validate_svg(svg_text):
    svg_bytes = svg_text.encode("utf-8")
    if len(svg_bytes) > MAX_SVG_BYTES:
        raise ValueError("The SVG is larger than the 5 MB inspection limit.")
    if re.search(r"<!\s*(DOCTYPE|ENTITY)", svg_text, re.IGNORECASE):
        raise ValueError("The SVG contains a prohibited document type or entity.")
    if re.search(r"<\?xml-stylesheet\b", svg_text, re.IGNORECASE):
        raise ValueError("The SVG contains an external stylesheet instruction.")

    root = ET.fromstring(svg_text)
    if root.tag.rsplit("}", 1)[-1].lower() != "svg":
        raise ValueError("The API response did not contain an SVG root element.")

    for element in root.iter():
        element_name = element.tag.rsplit("}", 1)[-1].lower()
        if element_name in {"script", "foreignobject"}:
            raise ValueError(f"The SVG contains a prohibited {element_name} element.")
        if element_name == "style":
            style_text = element.text or ""
            if "@import" in style_text.lower():
                raise ValueError("The SVG contains an external style import.")
            for reference in re.findall(r"url\((.*?)\)", style_text, re.IGNORECASE):
                reference = reference.strip().strip("\"'")
                if not reference.startswith("#"):
                    raise ValueError("The SVG refers to an external resource.")

        for attribute, value in element.attrib.items():
            attribute_name = attribute.rsplit("}", 1)[-1].lower()
            if attribute_name.startswith("on"):
                raise ValueError("The SVG contains an event handler attribute.")
            if attribute_name in {"href", "src"} and value.strip() and not value.strip().startswith("#"):
                raise ValueError("The SVG refers to an external resource.")
            if attribute_name == "style" and "@import" in value.lower():
                raise ValueError("The SVG contains an external style import.")
            for reference in re.findall(r"url\((.*?)\)", value, re.IGNORECASE):
                reference = reference.strip().strip("\"'")
                if not reference.startswith("#"):
                    raise ValueError("The SVG refers to an external resource.")


def read_error_message(error):
    try:
        body = json.loads(error.read().decode("utf-8"))
        return body.get("error", {}).get("message", "The API returned an error.")
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
        return "The API returned an unreadable error response."


def get_api_key():
    api_key = os.environ.get("ESPRESSO_API_KEY")
    if api_key:
        return api_key
    if not ENV_PATH.is_file():
        return None

    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, separator, value = line.partition("=")
        if separator and name.strip() == "ESPRESSO_API_KEY":
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            return value or None
    return None


def main():
    api_key = get_api_key()
    if not api_key:
        print(
            "ESPRESSO_API_KEY was not found in the environment or .env file.",
            file=sys.stderr,
        )
        return 1

    request_body = json.dumps(
        {
            "model": MODEL,
            "messages": [{"role": "user", "content": PROMPT}],
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=request_body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            response_body = json.loads(response.read().decode("utf-8"))
        svg_text = response_body["choices"][0]["message"]["content"]
        if not isinstance(svg_text, str) or not svg_text.strip():
            raise ValueError("The API response did not include SVG content.")
        svg_text = svg_text.strip()
        validate_svg(svg_text)
    except urllib.error.HTTPError as error:
        print(f"F13 returned HTTP {error.code}: {read_error_message(error)}", file=sys.stderr)
        return 1
    except urllib.error.URLError as error:
        print(f"Could not reach F13: {error.reason}", file=sys.stderr)
        return 1
    except (json.JSONDecodeError, KeyError, IndexError, TypeError, ET.ParseError, ValueError) as error:
        print(f"Could not use the F13 response: {error}", file=sys.stderr)
        return 1

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = OUTPUT_PATH.with_suffix(".svg.tmp")
    temporary_path.write_text(svg_text + "\n", encoding="utf-8")
    temporary_path.replace(OUTPUT_PATH)
    print(f"Saved validated SVG to {OUTPUT_PATH}")
    print("Open preview.html and choose this file to inspect it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
