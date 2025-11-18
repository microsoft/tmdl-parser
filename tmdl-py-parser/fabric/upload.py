import os
import json
import logging
import requests

logger = logging.getLogger(__name__)


def upload_files_to_fabric(
    token, folder_path, lakehouse_path, workspace_id, dataset_id
):
    """
    Upload all JSON files in 'folder_path' to Microsoft Fabric Lakehouse.
    Tables are uploaded under a 'tables/' subfolder in the Lakehouse path.
    """
    tables_folder = os.path.join(folder_path, "tables")
    remote_tables_path = f"{lakehouse_path}/{workspace_id}/{dataset_id}/tables"

    # Upload tables from subfolder
    if os.path.exists(tables_folder):
        for filename in os.listdir(tables_folder):
            if filename.endswith(".json"):
                file_path = os.path.join(tables_folder, filename)
                _upload_single_file_to_fabric(
                    token, file_path, f"{remote_tables_path}/{filename}"
                )
    else:
        print("⚠️ No 'tables' subfolder found in the output folder.")

    # Upload other JSON files at root level
    for filename in os.listdir(folder_path):
        if filename.endswith(".json") and filename != "unknown.json":
            file_path = os.path.join(folder_path, filename)
            target_path = f"{lakehouse_path}/{workspace_id}/{dataset_id}/{filename}"
            _upload_single_file_to_fabric(token, file_path, target_path)


def _upload_single_file_to_fabric(token, file_path, target_path):
    """
    Upload a single JSON file to the specified Fabric Lakehouse path.
    """
    filename = os.path.basename(file_path)

    with open(file_path, "r", encoding="utf-8") as f:
        file_data = json.load(f)

    base_url = "https://onelake.dfs.fabric.microsoft.com"
    put_url = f"{base_url}/{target_path}?resource=file"
    patch_url = f"{base_url}/{target_path}?action=append&position=0&flush=true"

    # PUT request - create or reset the file
    put_headers = {
        "x-ms-version": "2020-10-02",
        "Content-Length": "0",
        "Authorization": f"Bearer {token}",
    }
    put_response = requests.put(put_url, headers=put_headers)
    if put_response.status_code not in [200, 201]:
        print(
            f"⚠️ PUT failed for {filename}: {put_response.status_code}, {put_response.text}"
        )
        return

    # PATCH request - upload content
    payload = json.dumps(file_data)
    patch_headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }
    patch_response = requests.patch(patch_url, headers=patch_headers, data=payload)
    if patch_response.status_code == 202:
        logger.info(f"Successfully uploaded {filename} to Fabric.")
    else:
        logger.error(
            f"⚠️ PATCH failed for {filename}: {patch_response.status_code}, {patch_response.text}"
        )