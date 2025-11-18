import re
import logging

logger = logging.getLogger(__name__)


def parse_expression_tmdl(file_path):
    with open(file_path, "r", errors="ignore") as f:
        content = f.read()

    expressions = []
    raw_expressions = re.split(r"\n(?=expression\s)", content)

    for block in raw_expressions:
        if not block.startswith("expression"):
            continue

        expr_data = {}

        # Parse expression declaration line
        header_match = re.match(
            r"expression\s+(\w+)\s*=\s*(.+?)\s+meta\s+\[(.+?)\]",
            block,
            re.DOTALL,
        )
        if header_match:
            expr_data["name"] = header_match.group(1).strip()
            expr_data["value"] = header_match.group(2).strip()
            expr_data["meta"] = {}
            meta_props = header_match.group(3).split(",")
            for prop in meta_props:
                if "=" in prop:
                    key, val = prop.split("=", 1)
                    expr_data["meta"][key.strip()] = val.strip().replace('"', "")
        else:
            continue

        # Extract simple attributes like lineageTag, queryGroup
        for key in ["lineageTag", "queryGroup"]:
            match = re.search(rf"{key}:\s*(.+)", block)
            if match:
                expr_data[key] = match.group(1).strip()

        # Extract annotations
        annotations = re.findall(r"annotation\s+(.+?)\s*=\s*(.+)", block)
        if annotations:
            expr_data["annotations"] = {a[0].strip(): a[1].strip() for a in annotations}

        expressions.append(expr_data)

    return expressions