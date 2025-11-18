import logging

logger = logging.getLogger(__name__)


def detect_tmdl_type(file_path: str) -> str:
    """Detect the type of TMDL file by reading its content."""
    with open(file_path, "r", errors="ignore") as f:
        header = f.read(100).strip()

    if header.startswith("table"):
        return "table"
    elif header.startswith("expression"):
        return "expression"
    elif header.startswith("relationship"):
        return "relationship"
    elif header.startswith("model"):
        return "model"
    else:
        logger.warning(f"Unknown TMDL type for file: {file_path}")
        return "unknown"