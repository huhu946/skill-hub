"""Read-only review of explicit slide shapes in presentation order."""
import argparse
import posixpath
from collections import defaultdict
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def review(root):
    flags = defaultdict(list)
    boxes = defaultdict(list)
    for shape in root.iter():
        p = shape.find("./{*}spPr")
        if p is None:
            continue
        meta = shape.find("./*/{*}cNvPr")
        if meta is None:
            continue
        name = f"{meta.get('name')} #{meta.get('id')}"
        geom = p.find("./{*}prstGeom")
        kind = geom.get("prst", "") if geom is not None else ""
        if kind.startswith("round"):
            flags[name].append("rounded box or pill")
        for effect in ("outerShdw", "innerShdw", "glow", "gradFill"):
            if p.find(".//{*}" + effect) is not None:
                flags[name].append(effect)
        size = p.find("./{*}xfrm/{*}ext")
        if size is None or kind not in ("rect", "roundRect") or p.find("./{*}solidFill") is None:
            continue
        w, h = int(size.get("cx")), int(size.get("cy"))
        if 0 < min(w, h) <= max(w, h) / 12:
            flags[name].append("thin strip")
        elif min(w, h) > 300000:
            # Group similar dimensions in 0.05-inch increments.
            boxes[round(w / 45720), round(h / 45720)].append(name)
    for group in boxes.values():
        if len(group) >= 3:
            for name in group:
                flags[name].append("repeated filled rectangle")
    return flags


def scan(path):
    total = count = 0
    with ZipFile(path) as z:
        doc = ET.fromstring(z.read("ppt/presentation.xml"))
        rels = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        targets = {e.get("Id"): e.get("Target") for e in rels}
        for total, item in enumerate(doc.findall("./{*}sldIdLst/{*}sldId"), 1):
            rid = next(v for k, v in item.attrib.items() if k.endswith("}id"))
            part = posixpath.normpath(posixpath.join("ppt", targets[rid])).lstrip("/")
            for name, reasons in review(ET.fromstring(z.read(part))).items():
                count += 1
                print(f"{total:02d}  {name}  {', '.join(reasons)}")
    print(f"{total} slides, {count} objects to review. Rendered inspection still required.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck")
    scan(parser.parse_args().deck)
