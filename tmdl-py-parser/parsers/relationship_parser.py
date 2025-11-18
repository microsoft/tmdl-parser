import re
import logging

logger = logging.getLogger(__name__)


def parse_relationships_tmdl(file_path):
    with open(file_path, "r", errors="ignore") as f:
        content = f.read()

    relationships = []

    # Split individual blocks by "relationship "
    raw_relationships = re.split(r"\n(?=relationship\s)", content)

    for block in raw_relationships:
        if not block.startswith("relationship"):
            continue

        relationship_data = {}

        # Extract relationship ID
        r_id_match = re.match(r"relationship\s+([^\s]+)", block)
        if r_id_match:
            relationship_data["id"] = r_id_match.group(1).strip()

        # Extract behavior
        behavior_match = re.search(r"joinOnDateBehavior:\s*(.+)", block)
        if behavior_match:
            relationship_data["joinOnDateBehavior"] = behavior_match.group(1).strip()

        # Extract fromColumn
        from_match = re.search(r"fromColumn:\s*'(.+?)'\.(.+)", block)
        if from_match:
            relationship_data["from"] = {
                "table": from_match.group(1).strip(),
                "column": from_match.group(2).strip(),
            }

        # Extract toColumn
        to_match = re.search(r"toColumn:\s*'?(.*?)(?:'?)\.(.+)", block)
        if to_match:
            relationship_data["to"] = {
                "table": to_match.group(1).strip(),
                "column": to_match.group(2).strip(),
            }

        relationships.append(relationship_data)

    return {"relationships": relationships}