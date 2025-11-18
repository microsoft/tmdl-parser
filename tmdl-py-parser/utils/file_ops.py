import os
import base64
import logging

logger = logging.getLogger(__name__)


def save_payloads_to_files(
    result_json, workspace_id, dataset_id, output_dir="output_fabric"
):
    """
    Save base64 inline payloads from Fabric definition result to files on disk.

    Returns:
        str: Path to the output folder for this workspace/dataset.
    """
    output_folder = os.path.join(output_dir, workspace_id, dataset_id)
    os.makedirs(output_folder, exist_ok=True)

    parts = result_json.get("definition", {}).get("parts", [])
    if not parts:
        print("No parts found in result.")
        return output_folder

    for part in parts:
        path = part.get("path")
        payload = part.get("payload")
        payload_type = part.get("payloadType")

        if payload and payload_type == "InlineBase64":
            decoded_bytes = base64.b64decode(payload)

            file_path = os.path.join(output_folder, path)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)

            with open(file_path, "wb") as f:
                f.write(decoded_bytes)
        else:
            print(
                f"Skipping part with path {path} — no payload or type not InlineBase64"
            )

    logger.info(f"Saved payloads to {output_folder}")
    return output_folder