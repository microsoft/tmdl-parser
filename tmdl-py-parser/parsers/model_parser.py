import re
import logging

logger = logging.getLogger(__name__)


def parse_model_tmdl(file_path):
    with open(file_path, "r", errors="ignore") as f:
        content = f.read()

    model_info = {"metadata": {}, "queryGroups": [], "annotations": {}, "refTables": []}

    # Extract model metadata
    model_meta = re.findall(r"(\w+):\s*(.+)", content.split("queryGroup")[0])
    for key, value in model_meta:
        model_info["metadata"][key.strip()] = value.strip()

    # Extract query groups and their internal annotations
    raw_groups = re.findall(r"queryGroup\s+(.+?)\n\n", content, re.DOTALL)
    for group_block in raw_groups:
        group_data = {"name": None, "annotations": {}}
        lines = group_block.splitlines()
        if not lines:
            continue
        group_data["name"] = lines[0].strip()
        for line in lines[1:]:
            if "annotation" in line:
                key, val = re.search(r"annotation\s+(.+?)\s*=\s*(.+)", line).groups()
                group_data["annotations"][key.strip()] = val.strip()
        model_info["queryGroups"].append(group_data)

    # Extract all top-level annotations
    annotations = re.findall(r"annotation\s+(.+?)\s*=\s*(.+)", content)
    for key, value in annotations:
        model_info["annotations"][key.strip()] = value.strip()

    # Extract referenced tables
    ref_tables = re.findall(r"ref table\s+(.+)", content)
    for table_ref in ref_tables:
        model_info["refTables"].append(table_ref.strip().strip("'"))

    return model_info