"""Create clean reveal and motion variants from the saved F13 SVG."""

from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "sunflower.svg"
SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)


def local_name(element):
    return element.tag.rsplit("}", 1)[-1]


def remove_unneeded_art(parent, keep_background):
    for child in list(parent):
        if child.get("data-role") == "background" and not keep_background:
            parent.remove(child)
            continue
        if child.get("data-part") == "soil" and not keep_background:
            parent.remove(child)
            continue
        if child.get("data-labels") is not None:
            parent.remove(child)
            continue
        if local_name(child) in {"title", "desc", "text"}:
            parent.remove(child)
            continue
        remove_unneeded_art(child, keep_background)


def add_style(root, css):
    style = ET.Element(f"{{{SVG_NS}}}style", {"type": "text/css"})
    style.text = css
    root.insert(0, style)


def main():
    root = ET.parse(SOURCE).getroot()

    silhouette = deepcopy(root)
    remove_unneeded_art(silhouette, keep_background=False)
    silhouette.set("aria-label", "Black silhouette made from the generated SVG parts")
    ET.ElementTree(silhouette).write(
        HERE / "sunflower-silhouette.svg", encoding="utf-8", xml_declaration=True
    )

    animated = deepcopy(root)
    add_style(
        animated,
        """
        @keyframes flower-breathe {
          0%, 100% { transform: scale(1) rotate(0deg); }
          50% { transform: scale(1.12) rotate(5deg); }
        }
        @keyframes leaf-sway {
          0%, 100% { transform: rotate(0deg); }
          50% { transform: rotate(-5deg); }
        }
        [data-part="flower"] {
          transform-box: fill-box;
          transform-origin: 50% 80%;
          animation: flower-breathe 1.8s ease-in-out infinite;
        }
        [data-part="leaf"] {
          transform-box: fill-box;
          transform-origin: 50% 50%;
          animation: leaf-sway 2.6s ease-in-out infinite;
        }
        @media (prefers-reduced-motion: reduce) {
          [data-part="flower"], [data-part="leaf"] { animation: none; }
        }
        """,
    )
    animated.set("aria-label", "F13 plant SVG with CSS motion on its flower and leaves")
    ET.ElementTree(animated).write(
        HERE / "sunflower-animated.svg", encoding="utf-8", xml_declaration=True
    )

    print("Prepared sunflower-silhouette.svg and sunflower-animated.svg")


if __name__ == "__main__":
    main()
