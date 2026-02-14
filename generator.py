#!/usr/bin/env python3
"""
Model-Driven Code Generator
============================
Parses a draw.io (.xml) class-diagram file and emits one Java source
file per class into a configurable output directory.

Translational semantics
-----------------------
* Vertex  (vertex="1")          → public class
* Edge    (edge="1")
  - hollow-triangle style       → extends (inheritance)
  - solid-arrow with label      → association field
    • Cardinality (1) or (0..1) → private TargetClass label;
    • Cardinality (*) or (1..*) → private List<TargetClass> label = new ArrayList<>();

Usage
-----
    python generator.py                          # uses defaults
    python generator.py <input.xml> <out-dir>    # custom paths
"""

import os
import re
import sys
import xml.etree.ElementTree as ET


# ──────────────────────────── Parsing helpers ────────────────────────────

def _is_inheritance_edge(style: str) -> bool:
    """Return True when the edge style indicates an inheritance arrow
    (hollow triangle = endArrow=block with endFill=0)."""
    if not style:
        return False
    props = {}
    for part in style.split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            props[k.strip()] = v.strip()
    return props.get("endArrow") == "block" and props.get("endFill") == "0"


def _parse_label(raw_label: str):
    """Parse an association label such as ``contains (1..*)`` and return
    ``(field_name, cardinality_str)`` or ``None`` if unparseable."""
    if not raw_label:
        return None
    # Strip any HTML tags that draw.io might inject
    raw_label = re.sub(r"<[^>]+>", "", raw_label).strip()
    m = re.match(r"(\w+)\s*\(([^)]+)\)", raw_label)
    if not m:
        return None
    return m.group(1).strip(), m.group(2).strip()


def _is_many(cardinality: str) -> bool:
    """Return True for cardinalities that map to List<>."""
    return cardinality in ("*", "1..*", "0..*")


# ──────────────────────────── Core logic ─────────────────────────────────

def parse_model(xml_path: str):
    """Parse a draw.io XML file and return ``(classes, inheritances, associations)``.

    * classes        – dict  { cell_id: class_name }
    * inheritances   – list  [ (child_name, parent_name) ]
    * associations   – list  [ (source_name, target_name, field_name, is_list) ]
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # Collect all <mxCell> elements regardless of nesting depth
    cells = list(root.iter("mxCell"))

    classes: dict[str, str] = {}        # id → name
    edges: list[dict] = []              # raw edge dicts

    for cell in cells:
        cid = cell.get("id")
        if cell.get("vertex") == "1":
            name = (cell.get("value") or "").strip()
            if name:
                classes[cid] = name
        elif cell.get("edge") == "1":
            edges.append({
                "style":  cell.get("style", ""),
                "source": cell.get("source"),
                "target": cell.get("target"),
                "value":  cell.get("value", ""),
            })

    inheritances: list[tuple[str, str]] = []
    associations: list[tuple[str, str, str, bool]] = []

    for e in edges:
        src = e["source"]
        tgt = e["target"]
        if src not in classes or tgt not in classes:
            continue

        if _is_inheritance_edge(e["style"]):
            # source class extends target class
            inheritances.append((classes[src], classes[tgt]))
        else:
            parsed = _parse_label(e["value"])
            if parsed:
                field_name, cardinality = parsed
                associations.append((
                    classes[src],
                    classes[tgt],
                    field_name,
                    _is_many(cardinality),
                ))

    return classes, inheritances, associations


# ──────────────────────────── Code emission ──────────────────────────────

def _emit_java(class_name: str,
               parent: str | None,
               fields: list[tuple[str, str, bool]],
               ) -> str:
    """Return the full text of a Java source file.

    *fields* is a list of ``(field_name, target_class, is_list)`` tuples.
    """
    needs_import = any(is_list for _, _, is_list in fields)

    lines: list[str] = []
    if needs_import:
        lines.append("import java.util.*;")
        lines.append("")

    header = f"public class {class_name}"
    if parent:
        header += f" extends {parent}"
    header += " {"
    lines.append(header)

    if fields:
        for field_name, target_class, is_list in fields:
            if is_list:
                lines.append(
                    f"    private List<{target_class}> {field_name} = new ArrayList<>();"
                )
            else:
                lines.append(f"    private {target_class} {field_name};")

    lines.append("}")
    lines.append("")  # trailing newline
    return "\n".join(lines)


def generate(xml_path: str, out_dir: str) -> None:
    """End-to-end generation: parse *xml_path*, write Java files to *out_dir*."""

    classes, inheritances, associations = parse_model(xml_path)

    # Build lookup structures
    parent_map: dict[str, str] = {}          # child → parent
    for child, parent in inheritances:
        parent_map[child] = parent

    # field list per source class: [ (field_name, target_class, is_list) ]
    fields_map: dict[str, list] = {name: [] for name in classes.values()}
    for src, tgt, field_name, is_list in associations:
        fields_map.setdefault(src, []).append((field_name, tgt, is_list))

    os.makedirs(out_dir, exist_ok=True)

    for class_name in classes.values():
        java_src = _emit_java(
            class_name,
            parent_map.get(class_name),
            fields_map.get(class_name, []),
        )
        path = os.path.join(out_dir, f"{class_name}.java")
        with open(path, "w", encoding="utf-8") as f:
            f.write(java_src)
        print(f"  ✓ {path}")


# ──────────────────────────── CLI entry-point ────────────────────────────

def main() -> None:
    default_input  = os.path.join("examples", "default", "model", "university.xml")
    default_output = os.path.join("examples", "default", "src-gen")

    xml_path = sys.argv[1] if len(sys.argv) > 1 else default_input
    out_dir  = sys.argv[2] if len(sys.argv) > 2 else default_output

    print(f"[generator] Input : {xml_path}")
    print(f"[generator] Output: {out_dir}\n")

    generate(xml_path, out_dir)

    print("\nDone.")


if __name__ == "__main__":
    main()
