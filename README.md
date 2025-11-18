# Python TMDL Parser & Microsoft Fabric Semantic Model Exporter

PS: Hi, this is Rad — not ChatGPT (it handled the rest).
The goal of this project is to give me a complete picture of my Fabric Capacity: datasets, reports, data sources, etc. It helps me track which fields and measures are used, and exactly where they’re referenced across all reports. Something I am still working on, so don't get surprised to see some references to "report" function or folder.
I hope this will make your life easier.

A complete Python application for exporting, parsing, and transforming Microsoft Fabric Semantic Model definitions (TMDL files). This application automates:

* Downloading semantic model definitions
* Decoding & saving `.tmdl` files
* Parsing tables, measures, metadata, expressions, and relationships
* Converting parsed content into structured JSON
* Uploading the results back to Microsoft Fabric OneLake

Whether you're a BI Engineer, Data Engineer, or building automated governance pipelines, this tool provides a robust end-to-end solution.

---

# 🚀 Features

### ✔ Microsoft Fabric Integration

* Authenticate using Azure AD Client Credentials
* Automatic token acquisition
* Retrieve semantic model definitions
* Poll long-running operations

### ✔ Full TMDL Parsing

Extracts:

* Tables
* Partitions
* Measures
* Columns & calculated columns
* Expressions
* Relationships
* Model metadata
* Annotations

### ✔ JSON Conversion

Outputs fully structured JSON, ready for:

* Governance audits
* Lineage tools
* Metadata catalogs
* Automated documentation

### ✔ Upload to OneLake

Uploads parsed JSON files back into:

```
Files/Datasets/<workspace>/<dataset>/
```

### ✔ Clean & Modular Architecture

Logical module separation:

```
parsers/
fabric/
utils/
logging_config/
```

### ✔ Developer-Friendly

* Color-coded logging
* Docker support
* Modern packaging (`pyproject.toml`)

---

# 📁 Project Structure

```text
tmdl_app/
│
├── app.py
├── config.json
├── requirements.txt
├── pyproject.toml
├── Dockerfile
│
├── logging_config/
│   └── logger.py
│
├── parsers/
│   ├── detect.py
│   ├── table_parser.py
│   ├── expression_parser.py
│   ├── relationship_parser.py
│   ├── model_parser.py
│   └── definition_parser.py
│
├── fabric/
│   ├── auth.py
│   ├── workspace.py
│   ├── semantic_model.py
│   └── upload.py
│
└── utils/
    └── file_ops.py
```

---

# 🛠️ Installation Guide (Full Steps)

Below are **all setup steps required** to run this application successfully.

---

# 1️⃣ Prerequisites

### ✔ Install Python 3.10 or newer

[https://www.python.org/downloads/](https://www.python.org/downloads/)

### ✔ Install Git

[https://git-scm.com/downloads](https://git-scm.com/downloads)

### ✔ Ensure pip is up to date

```bash
python -m pip install --upgrade pip
```

### ✔ Optional (recommended): Install Docker

[https://www.docker.com/products/docker-desktop/](https://www.docker.com/products/docker-desktop/)

---

# 2️⃣ Clone the Repository

```bash
git clone https://github.com/microsoft/tmdl-parser.git
cd cd .\tmdl-parser\tmdl-py-parser\
```

---

# 3️⃣ Create and Activate a Virtual Environment

### Create venv:

```bash
python -m venv venv
```

### Activate:

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

---

# 4️⃣ Install Required Python Packages

### Using requirements.txt

```bash
pip install -r requirements.txt
```
---

# 5️⃣ Configure the Application

rename `config.example.json` to  `config.json` update your values:

```json
{
  "global": {
    "key": "<fernet-key>"
  },
  "azure_ad": {
    "auth_url": "https://login.microsoftonline.com/<tenant-id>/oauth2/token",
    "client_id": "<app-id>",
    "client_secret": "<encrypted-or-plain-client-secret>"
  },
  "fabric": {
    "endpoint": "https://api.fabric.microsoft.com/v1/",
    "fabric_resource": "https://api.fabric.microsoft.com/",
    "azure_resource": "https://analysis.windows.net/powerbi/api"
  }
}
```

### ✔ Generate a Fernet Key (if needed)

```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

### ✔ Encrypt your client secret

```python
from cryptography.fernet import Fernet
f = Fernet(<your-key-here>)
print(f.encrypt(b"<your-secret>").decode())
```

---

# 6️⃣ Run the Application

```bash
python app.py
```

The workflow will:

1. Retrieve all Fabric Workspaces
2. Retrieve each Workspace's Semantic Models
3. Trigger semantic model export
4. Decode and save `.tmdl` files
5. Parse TMDL → JSON
6. Upload results to OneLake

---

# 7️⃣ Output Structure

```
output_fabric/<workspace>/<dataset>/
│
├── tables/
│   ├── Sales.json
│   ├── Products.json
│   └── Customers.json
│
├── relationships.json
├── expressions.json
├── models.json
└── unknown.json
```