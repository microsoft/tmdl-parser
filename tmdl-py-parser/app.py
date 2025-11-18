import json
import logging
from logging_config import setup_logging
from fabric.auth import get_fabric_token, decrypt_string
from fabric.workspace import get_fabric_workspaces, get_fabric_datasets
from fabric.semantic_model import get_semantic_model_definition
from fabric.upload import upload_files_to_fabric
from utils.file_ops import save_payloads_to_files
from parsers.definition_parser import parse_all_tmdl_in_definition_folder


def main():
    setup_logging()
    logger = logging.getLogger("app")
    logger.info("Application started")

    # Load config
    config_path = "config.json"
    with open(config_path, "r") as f:
        config = json.load(f)

    key = config["global"]["key"]
    client_secret = config["azure_ad"]["client_secret"]
    endpoint = config["fabric"]["endpoint"]

    # Tokens
    azure_token = get_fabric_token(
        config["azure_ad"]["auth_url"],
        config["azure_ad"]["client_id"],
        decrypt_string(key, client_secret),
        config["fabric"].get("azure_resource"),
    )

    fabric_token = get_fabric_token(
        config["azure_ad"]["auth_url"],
        config["azure_ad"]["client_id"],
        decrypt_string(key, client_secret),
        config["fabric"].get("fabric_resource"),
    )

    lakehouse_path = config["fabric"]["lakehouse_path"]

    workspaces = get_fabric_workspaces(fabric_token)
    if not workspaces or "value" not in workspaces:
        logger.error("No workspaces returned from Fabric.")
        return

    for workspace in workspaces["value"]:
        workspace_id = workspace["id"]
        logger.info(f"Processing workspace: {workspace_id}")

        datasets = get_fabric_datasets(fabric_token, workspace_id)
        if not datasets or "value" not in datasets:
            logger.warning(f"No datasets found for workspace {workspace_id}")
            continue

        for dataset in datasets["value"]:
            dataset_id = dataset["id"]
            logger.info(f"Processing dataset: {dataset_id}")

            # Get semantic model definition
            payload_result = get_semantic_model_definition(
                fabric_token, endpoint, workspace_id, dataset_id
            )

            # Save payloads (TMDL files) to disk
            output_folder = save_payloads_to_files(
                payload_result,
                workspace_id,
                dataset_id,
            )

            # Parse TMDL files and generate JSON
            parse_all_tmdl_in_definition_folder(
                output_folder,
                output_folder,
                workspace_id,
                dataset_id,
            )

            # Upload generated JSON back to Fabric Lakehouse
            upload_files_to_fabric(azure_token, output_folder, lakehouse_path, workspace_id, dataset_id)

    logger.info("Processing completed.")

if __name__ == "__main__":
    main()
