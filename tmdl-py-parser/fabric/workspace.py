import logging
import requests
from requests.exceptions import RequestException, Timeout

logger = logging.getLogger(__name__)


def get_fabric_workspaces(fabric_token, retries=1, timeout=10):
    """
    Fetch the list of Fabric workspaces with robust error handling.
    """
    url = "https://api.fabric.microsoft.com/v1/workspaces/"
    headers = {"Authorization": f"Bearer {fabric_token}", "Accept": "application/json"}

    for attempt in range(retries + 1):
        try:
            response = requests.get(url, headers=headers, timeout=timeout)

            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                print("❌ Unauthorized: Check if the token is valid or expired.")
            elif response.status_code == 403:
                print("🚫 Forbidden: Token might lack proper permissions.")
            elif response.status_code == 404:
                print("🔍 Not found: Check if the API endpoint is correct.")
            else:
                print(
                    f"⚠ Unexpected status code {response.status_code}: {response.text}"
                )

        except Timeout:
            print(f"⏱ Request timed out after {timeout}s.")
        except RequestException as e:
            print(f"❗ Request failed: {e}")

        if attempt < retries:
            print(f"🔁 Retrying... ({attempt + 1}/{retries})")

    print("❌ Failed to fetch Fabric workspaces after multiple attempts.")
    return None


def get_fabric_datasets(fabric_token, workspace_id, retries=1, timeout=10):
    url = f"https://api.fabric.microsoft.com/v1/workspaces/{workspace_id}/semanticModels"
    headers = {"Authorization": f"Bearer {fabric_token}", "Accept": "application/json"}

    for attempt in range(retries + 1):
        try:
            response = requests.get(url, headers=headers, timeout=timeout)

            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                print("❌ Unauthorized: Check if the token is valid or expired.")
            elif response.status_code == 403:
                print("🚫 Forbidden: Token might lack proper permissions.")
            elif response.status_code == 404:
                print("🔍 Not found: Check if the API endpoint is correct.")
            else:
                print(
                    f"⚠ Unexpected status code {response.status_code}: {response.text}"
                )

        except Timeout:
            print(f"⏱ Request timed out after {timeout}s.")
        except RequestException as e:
            print(f"❗ Request failed: {e}")

        if attempt < retries:
            print(f"🔁 Retrying... ({attempt + 1}/{retries})")

    print("❌ Failed to fetch Fabric datasets after multiple attempts.")
    return None