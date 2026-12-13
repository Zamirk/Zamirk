"""Finish the daily light and dark Platane/snk contribution grids."""
from pathlib import Path
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)


def style_grid(path, dark_palette=None):
    tree = ET.parse(path)
    svg = tree.getroot()
    # Leave room for the snake to move outside the grid, without the progress bar.
    for bar in svg.findall(f"{{{SVG}}}rect"):
        if "u" in bar.get("class", "").split():
            svg.remove(bar)
    if svg.get("viewBox") == "-16 -32 880 192":
        svg.set("viewBox", "-16 -17 880 146")
        svg.set("height", "146")

    # Animate the eyes and head as one, using the generator's own keyframes.
    head = svg.find(f"{{{SVG}}}rect[@class='s s0']")
    if head is not None:
        group = ET.SubElement(svg, f"{{{SVG}}}g", {"class": head.attrib.pop("class")})
        svg.remove(head)
        group.append(head)
        for x in ("5.25", "10.75"):
            ET.SubElement(group, f"{{{SVG}}}circle", cx=x, cy="8", r="1.45", fill="#0d1117")

    motion = ET.SubElement(svg, f"{{{SVG}}}style")
    motion.text = (
        "@media (prefers-reduced-motion: reduce){.c,.s{animation:none}}"
    )
    tree.write(path, encoding="utf-8")

    # GitHub rewrites colour-scheme conditions in <picture> when a theme is
    # selected. Keep the motion condition separate and theme the still SVG here.
    motion.text = ".c,.s{animation:none!important}"
    if dark_palette:
        motion.text += "@media (prefers-color-scheme:dark){" + dark_palette + "}"
    tree.write(path.with_name(path.name.replace("snake", "snake-still")), encoding="utf-8")

    # The generator puts the palette in its first :root rule.
    css = svg.findtext(f"{{{SVG}}}style", "")
    return css.split("}", 1)[0] + "}" if css.startswith(":root{") else None


dark = style_grid(Path("dist/github-contribution-grid-snake-dark.svg"))
style_grid(Path("dist/github-contribution-grid-snake.svg"), dark)
