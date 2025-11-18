import os
import re
import json
import logging

from .detect import detect_tmdl_type

logger = logging.getLogger(__name__)


def parse_partition_block(name, block):
    """Parse a partition block and extract name, type, mode, source (as raw string), and annotations."""
    partition = {"name": name}

    # Extract type after "=" (e.g., "= calculated")
    type_match = re.search(r"=\s*(\w+)", block)
    if type_match:
        partition["type"] = type_match.group(1)

    # Extract mode
    mode_match = re.search(r"mode:\s*(\w+)", block)
    if mode_match:
        partition["mode"] = mode_match.group(1)

    # Extract source block as raw string
    source_match = re.search(r"source\s*=\s*(\{.*?\})", block, re.DOTALL)
    if source_match:
        partition["source"] = source_match.group(1).strip()
    else:
        partition["source"] = None

    # Extract annotations
    annotations = re.findall(r"annotation\s+(.+?)\s*=\s*(.+)", block)
    if annotations:
        partition["annotations"] = {k.strip(): v.strip() for k, v in annotations}

    return partition


def parse_table_tmdl(file_path, include_partitions=False):
    """Parse a .tmdl file to extract table name, columns, calculated columns, measures, and partitions."""
    with open(file_path, "r", errors="ignore") as f:
        content = f.read()

    table_data = {
        "table_name": None,
        "columns": [],
        "calculated_columns": [],
        "measures": [],
    }
    if include_partitions:
        table_data["partitions"] = []

    # Extract table name
    table_match = re.search(r"table\s+'?(.+?)'?\n", content)
    if table_match:
        table_data["table_name"] = table_match.group(1).strip()

    # Process partitions
    partition_pattern = r"(partition\s+'(.+?)'\s*=\s*.+?)(?=\n\s*(partition\s+'|column\s+'|measure\s+'|$))"
    partitions = re.findall(partition_pattern, content, re.DOTALL)

    for full_block, name, _ in partitions:
        if include_partitions:
            table_data["partitions"].append(
                parse_partition_block(name.strip(), full_block.strip())
            )

    # Remove partitions before further parsing
    content_no_partitions = re.sub(partition_pattern, "", content, flags=re.DOTALL)

    # Parse measures
    measure_pattern = (
        r"measure\s+'(.+?)'\s*=\s*(.+?)(?=\n\s*(measure|column|partition|$))"
    )
    for name, expression, _ in re.findall(
        measure_pattern, content_no_partitions, re.DOTALL
    ):
        measure_data = {"name": name.strip(), "expression": expression.strip()}

        for key, value in re.findall(r"^\s*(\w+):\s*(.+)$", expression, re.MULTILINE):
            measure_data[key] = value.strip()

        annotations = re.findall(r"annotation\s+(.+?)\s*=\s*(.+)", expression)
        if annotations:
            measure_data["annotations"] = {k.strip(): v.strip() for k, v in annotations}

        table_data["measures"].append(measure_data)

    # Parse columns (regular and calculated)
    column_pattern = r"column\s+(.+?)\n(.+?)(?=\n\s*(measure|column|partition|$))"

    for raw_name, block, _ in re.findall(
        column_pattern, content_no_partitions, re.DOTALL
    ):
        column_data = {}

        # Detect calculated column based on the presence of '='
        if "=" in raw_name:
            name, expr = raw_name.split("=", 1)
            column_data["name"] = name.strip().strip("'")
            column_data["expression"] = expr.strip()
            target_list = "calculated_columns"
        else:
            column_data["name"] = raw_name.strip().strip("'")
            target_list = "columns"

        # Extract metadata
        for key, value in re.findall(r"^\s*(\w+):\s*(.+)$", block, re.MULTILINE):
            column_data[key] = value.strip()

        # Extract annotations if present
        annotations = re.findall(r"annotation\s+(.+?)\s*=\s*(.+)", block)
        if annotations:
            column_data["annotations"] = {k.strip(): v.strip() for k, v in annotations}

        table_data[target_list].append(column_data)

    return table_data


def parse_all_tmdl_in_folder(folder_path, output_json_folder):
    os.makedirs(output_json_folder, exist_ok=True)

    for filename in os.listdir(folder_path):
        if filename.endswith(".tmdl"):
            full_path = os.path.join(folder_path, filename)
            parsed = parse_table_tmdl(full_path)

            # Create output file path
            table_name = parsed.get("table_name", os.path.splitext(filename)[0])
            json_path = os.path.join(output_json_folder, f"{table_name}.json")

            # Write to JSON file
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(parsed, f, indent=2)

    logger.info(f"JSON files saved in: {output_json_folder}")


def parse_all_tables_in_folder(folder_path, output_folder, include_partitions=False):
    os.makedirs(output_folder, exist_ok=True)

    for filename in os.listdir(folder_path):
        if filename.endswith(".tmdl"):
            full_path = os.path.join(folder_path, filename)
            try:
                parsed_data = parse_table_tmdl(full_path, include_partitions)
            except Exception as e:
                logger.error(f"Error parsing {filename}: {e}")
                continue
            output_name = parsed_data["table_name"] or os.path.splitext(filename)[0]
            output_path = os.path.join(output_folder, f"{output_name}.json")

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(parsed_data, f, indent=2)

    logger.info(f"Files saved in {output_folder}")