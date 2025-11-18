import logging
import time
import requests

logger = logging.getLogger(__name__)


def get_semantic_model_definition(
    fabric_token, endpoint, workspace_id, dataset_id, timeout=300, interval=5
):
    """
    Kick off getDefinition operation and poll until it succeeds, then return JSON result.
    """
    url = f"{endpoint}/workspaces/{workspace_id}/semanticModels/{dataset_id}/getDefinition"
    headers = {"Authorization": f"Bearer {fabric_token}"}

    response = requests.post(url, headers=headers)
    response.raise_for_status()

    operation_id = response.headers.get("x-ms-operation-id")
    if not operation_id:
        raise Exception("Operation ID not found in response headers.")

    status_url = f"{endpoint}operations/{operation_id}"
    start_time = time.time()

    while True:
        status_response = requests.get(status_url, headers=headers)
        status_response.raise_for_status()
        status_json = status_response.json()
        result_status = status_json.get("status")
        logger.info(f"Checking operation status: {result_status}")

        if result_status == "Succeeded":
            break
        elif result_status in ["Failed", "Canceled"]:
            raise Exception(f"Operation did not succeed. Status: {result_status}")

        if time.time() - start_time > timeout:
            logger.error("Operation timed out while waiting for 'Succeeded' status.")
            raise TimeoutError(
                "Operation timed out while waiting for 'Succeeded' status."
            )

        time.sleep(interval)

    result_url = f"{endpoint}operations/{operation_id}/result"
    result_response = requests.get(result_url, headers=headers)
    result_response.raise_for_status()

    return result_response.json()