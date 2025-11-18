import os
import json
import logging

from .detect import detect_tmdl_type
from .table_parser import parse_table_tmdl
from .expression_parser import parse_expression_tmdl
from .relationship_parser import parse_relationships_tmdl
from .model_parser import parse_model_tmdl

logger = logging.getLogger(__name__)


def parse_all_tmdl_in_definition_folder(
    folder_path, output_folder, workspace_id, dataset_id
):
    """
    Walk a definition folder, detect TMDL file types, parse them,
    and write JSON outputs (tables/, expressions.json, relationships.json, models.json).
    """
    os.makedirs(output_folder, exist_ok=True)
    tables_output_folder = os.path.join(output_folder, "tables")
    os.makedirs(tables_output_folder, exist_ok=True)

    results = {
        "expressions": [],
        "relationships": [],
        "models": [],
        "unknown": [],
    }

    for root, _, files in os.walk(folder_path):
        for filename in files:
            if not filename.endswith(".tmdl"):
                continue

            full_path = os.path.join(root, filename)
            tmdl_type = detect_tmdl_type(full_path)

            try:
                if tmdl_type == "table":
                    parsed_table = parse_table_tmdl(full_path, include_partitions=True)
                    parsed_table["workspace_id"] = workspace_id
                    parsed_table["dataset_id"] = dataset_id

                    table_name = (
                        parsed_table.get("table_name")
                        or os.path.splitext(filename)[0]
                    )
                    table_json_path = os.path.join(
                        tables_output_folder, f"{table_name}.json"
                    )
                    with open(table_json_path, "w", encoding="utf-8") as f:
                        json.dump(parsed_table, f, indent=2)

                elif tmdl_type == "expression":
                    parsed_expr = parse_expression_tmdl(full_path)
                    results["expressions"].extend(parsed_expr)

                elif tmdl_type == "relationship":
                    parsed_rel = parse_relationships_tmdl(full_path)
                    results["relationships"].extend(
                        parsed_rel.get("relationships", [])
                    )

                elif tmdl_type == "model":
                    parsed_model = parse_model_tmdl(full_path)
                    results["models"].append(parsed_model)

                else:
                    results["unknown"].append({"file": filename})

            except Exception as e:
                logger.error(f"Error parsing {filename}: {e}")

    # Write aggregated outputs
    for category, data in results.items():
        if not data:
            continue

        # Attach workspace/dataset IDs where applicable
        for item in data:
            if isinstance(item, dict):
                item.setdefault("workspace_id", workspace_id)
                item.setdefault("dataset_id", dataset_id)

        output_path = os.path.join(output_folder, f"{category}.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        logger.info(f"Saved {len(data)} items to {output_path}")