import json
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

from generate_svg import API_URL, MODEL, get_api_key, read_error_message, validate_svg


PROMPT = """Create one polished, colorful SVG interface asset: a horizontal temperature slider for a children's science game, on a transparent background. Use a clean, friendly vector style with rounded ends and a purple-to-orange heat palette. The slider has a long horizontal track, a colored progress fill, one large circular knob positioned halfway along the track, evenly spaced tick marks, and text labels 20°C, 60°C, and 100°C.

The SVG structure is important. Put the track in one group with id="slider-track"; the progress fill in one group with id="slider-fill"; the circular knob in one group with id="slider-knob"; all tick marks in one group with id="tick-marks"; and all three text labels in one group with id="temperature-labels". Each requested ID must appear exactly once as a <g> element. Keep these groups separate and make the IDs exactly as written. Do not use generic component IDs. Do not add scripts, CSS animation, callout lines, or extra objects. Return one complete SVG document."""
REQUIRED_GROUPS = (
    "slider-track",
    "slider-fill",
    "slider-knob",
    "tick-marks",
    "temperature-labels",
)
OUTPUT_PATH = Path(__file__).resolve().parent / "artifacts" / "slider-component-test.svg"


def inspect_groups(svg_text):
    root = ET.fromstring(svg_text)
    elements_by_id = {}
    for element in root.iter():
        element_id = element.attrib.get("id")
        if element_id:
            elements_by_id.setdefault(element_id, []).append(element)

    issues = []
    for group_id in REQUIRED_GROUPS:
        matches = elements_by_id.get(group_id, [])
        if len(matches) != 1:
            issues.append(f"{group_id}: expected once, found {len(matches)}")
        elif matches[0].tag.rsplit("}", 1)[-1].lower() != "g":
            issues.append(f"{group_id}: found, but it is not a <g> group")

    generic_ids = [element_id for element_id in elements_by_id if element_id.startswith("component-")]
    return issues, len(generic_ids)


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
        issues, generic_count = inspect_groups(svg_text)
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
    print(f"Generic component-* IDs: {generic_count}")
    if issues:
        print("Named group check: FAILED")
        for issue in issues:
            print(f"- {issue}")
    else:
        print("Named group check: PASSED; all five requested IDs are unique <g> elements.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
