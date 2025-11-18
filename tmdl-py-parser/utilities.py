import requests
from cryptography.fernet import Fernet
import os
import json
import subprocess
import logging
import logging.config


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(funcName)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("app.log"),
        ]
    )


setup_logging()
logger = logging.getLogger(__name__)
config_path = "config.json"

with open(config_path, "r") as f:
    config = json.load(f)

exe_path = config["tabular"]["exe_path"]


def get_token(auth_url, client_id, client_secret, scope=None, resource=None):
    """
    Get an Azure AD access token using client credentials flow.

    Parameters:
        auth_url (str): OAuth2 token endpoint.
        client_id (str): Azure AD app client ID.
        client_secret (str): Azure AD app client secret.
        scope (str, optional): API scope (for v2 endpoint).
        resource (str, optional): Resource URI (for v1 endpoint).

    Returns:
        str: access_token if successful, None otherwise.
    """
    payload_dict = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
    }

    if scope:
        payload_dict["scope"] = scope
    if resource:
        payload_dict["resource"] = resource

    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    try:
        response = requests.post(
            auth_url, headers=headers, data=payload_dict, timeout=10
        )
        response.raise_for_status() 
    except requests.exceptions.RequestException as e:

        logger.error(f"Network or request error: {e}")
        return None

    try:
        token_json = response.json()
    except ValueError as e:

        logger.error(f"Failed to decode JSON response: {e}")
        return None
    access_token = token_json.get("access_token")
    if not access_token:

        logger.error(f"Access token not found in response")
        return None
    logger.info("Power BI access token acquired successfully.")
    return access_token


def get_fabric_token(auth_url, client_id, client_secret, resource):
    """
    Get an Azure AD access token using client credentials flow.

    Parameters:
        auth_url (str): OAuth2 token endpoint.
        client_id (str): Azure AD app client ID.
        client_secret (str): Azure AD app client secret.
        scope (str, optional): API scope (for v2 endpoint).
        resource (str, optional): Resource URI (for v1 endpoint).

    Returns:
        str: access_token if successful, None otherwise.
    """
    payload_dict = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
    }

    payload_dict["resource"] = resource

    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    try:
        response = requests.post(
            auth_url, headers=headers, data=payload_dict, timeout=10
        )
        response.raise_for_status() 
    except requests.exceptions.RequestException as e:

        logger.error(f"Network or request error: {e}")
        return None

    try:
        token_json = response.json()
    except ValueError as e:

        logger.error(f"Failed to decode JSON response: {e}")
        return None
    access_token = token_json.get("access_token")
    if not access_token:

        logger.error(f"Access token not found in response")
        return None
    logger.info("Azure access token acquired successfully.")
    return access_token


def encrypt_string(key, plain_string):
    fernet = Fernet(key)
    client_secret_plain = plain_string
    client_secret_encrypted = fernet.encrypt(client_secret_plain)
    print("Encrypted client_secret:", client_secret_encrypted.decode())


def decrypt_string(key, encrypted_string):
    if isinstance(key, str):
        key = key.encode()
    fernet = Fernet(key)
    if isinstance(encrypted_string, str):
        encrypted_string = encrypted_string.encode()
    decrypted_bytes = fernet.decrypt(encrypted_string)
    return decrypted_bytes.decode()


def export_tabular_model(app, tenant, key, workspace, dataset, output_path=None):
    """
    Export a Tabular Model (BIM file) from Power BI using TabularEditor.exe with a service principal.

    Parameters:
        app (str): Azure AD App (Client ID)
        tenant (str): Azure AD Tenant ID
        key (str): Client secret
        workspace (str): Power BI workspace ID or name
        dataset (str): Dataset name or ID
        output_path (str, optional): Path to save the exported .bim file.
                                     Defaults to "C:\\Bulgari\\OliveSoft\\PBI Projects\\PBI Tools\\Model.bim"

    Returns:
        int: Exit code of the TabularEditor process.
    """

    # Default output path
    if output_path is None:
        output_path = r"C:\Bulgari\OliveSoft\PBI Projects\PBI Tools\Model.bim"

    # TabularEditor executable path (adjust if needed)
    # exe_path = r".\Tabular\TabularEditor.exe"
    if not os.path.exists(exe_path):
        raise FileNotFoundError(f"TabularEditor.exe not found at {exe_path}")

    # Build connection string
    conn_str = (
        f"Provider=MSOLAP;Data Source=powerbi://api.powerbi.com/v1.0/myorg/{workspace};"
        f"User ID=app:{app}@{tenant};Password={key};Persist Security Info=True;Impersonation Level=Impersonate"
    )

    # Build arguments for TabularEditor
    args = [exe_path, conn_str, dataset, "-B", output_path]

    # Call the external process
    try:
        print("Running TabularEditor...")
        result = subprocess.run(args, check=True)
        print("Export completed successfully.")
        return result.returncode
    except subprocess.CalledProcessError as e:
        print(f"❌ TabularEditor failed with exit code {e.returncode}")
        return e.returncode
