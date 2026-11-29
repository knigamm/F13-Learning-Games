import json
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from generate_svg import API_URL, MODEL, get_api_key, read_error_message, validate_svg


PROMPT = """Create a clean, precise SVG line chart titled "Heating water". Plot exactly these water-temperature readings as the kettle heats: 0 minutes = 20°C, 1 minute = 35°C, 2 minutes = 50°C, 3 minutes = 65°C, 4 minutes = 80°C, 5 minutes = 100°C. Use a horizontal time axis from 0 to 5 minutes and a vertical temperature axis from 0°C to 100°C. Include a line and a separate circular marker for every reading, clear axis labels, light grid lines, and a restrained blue palette with the final 100°C point highlighted in orange. Do not invent data or extra readings.

For inspecting SVG editability, try to group the chart parts separately with these exact IDs: "plot-area", "x-axis", "y-axis", "grid-lines", "data-line", "data-points", and "chart-labels". Each ID should be a <g> element. Keep the chart readable and uncluttered. Return one complete SVG document."""
REQUIRED_GROUPS = (
    "plot-area",
    "x-axis",
    "y-axis",
    "grid-lines",
    "data-line",
    "data-points",
    "chart-labels",
)
OUTPUT_PATH = Path(__file__).resolve().parent / "artifacts" / "chart-workbench.svg"


def inspect_svg(svg_text):
    root = ET.fromstring(svg_text)
    elements = list(root.iter())
    elements_by_id = {}
    for element in elements:
        element_id = element.attrib.get("id")
        if element_id:
            elements_by_id.setdefault(element_id, []).append(element)

    missing_or_invalid = []
    for group_id in REQUIRED_GROUPS:
        matches = elements_by_id.get(group_id, [])
        if len(matches) != 1:
            missing_or_invalid.append(f"{group_id}: expected once, found {len(matches)}")
        elif matches[0].tag.rsplit("}", 1)[-1].lower() != "g":
            missing_or_invalid.append(f"{group_id}: found, but it is not a <g> group")

    generic_count = sum(element_id.startswith("component-") for element_id in elements_by_id)
    text_content = [
        "".join(element.itertext()).strip()
        for element in elements
        if element.tag.rsplit("}", 1)[-1].lower() == "text"
    ]
    counts = Counter(element.tag.rsplit("}", 1)[-1].lower() for element in elements)
    return root, missing_or_invalid, generic_count, text_content, counts


def main():
    api_key = get_api_key()
    if not api_key:
        print("ESPRESSO_API_KEY was not found in the environment or .env file.", file=sys.stderr)
        return 1

    request_body = json.dumps(
        {"model": MODEL, "messages": [{"role": "user", "content": PROMPT}]}
    ).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=request_body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            body = json.loads(response.read().decode("utf-8"))
        svg_text = body["choices"][0]["message"]["content"]
        if not isinstance(svg_text, str) or not svg_text.strip():
            raise ValueError("The API response did not include SVG content.")
        svg_text = svg_text.strip()
        validate_svg(svg_text)
        root, missing_or_invalid, generic_count, text_content, counts = inspect_svg(svg_text)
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
    print(f"Saved SVG to {OUTPUT_PATH}")
    print(f"ViewBox: {root.attrib.get('viewBox', 'not specified')}")
    print(f"SVG elements: {dict(counts)}")
    print(f"Generic component-* IDs: {generic_count}")
    print(f"Visible text: {text_content[:12]}")
    if missing_or_invalid:
        print("Named group check: FAILED")
        for issue in missing_or_invalid:
            print(f"- {issue}")
    else:
        print(f"Named group check: PASSED; all {len(REQUIRED_GROUPS)} requested IDs are unique <g> elements.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
