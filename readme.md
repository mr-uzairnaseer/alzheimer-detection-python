# Alzheimer Disease Detection System

This is a Flask-based web application that uses a pre-trained Vision Transformer model to detect Alzheimer's disease from medical images.

## Setup Instructions

### 1. Extract the Project
Extract the contents of the ZIP file to a folder on your computer.

### 2. Open a Terminal
Open **PowerShell** or **Command Prompt** in the project folder.

### 3. Create a Virtual Environment (Recommended)
Run the following command to create a clean environment:
```bash
python -m venv venv
```

### 4. Activate the Virtual Environment
- **PowerShell**: `.\venv\Scripts\Activate.ps1`
- **Command Prompt (CMD)**: `venv\Scripts\activate`

### 5. Install Dependencies
Run this command to install the required Python libraries:
```bash
pip install -r requirements.txt
```
*Note: This may take a few minutes as it downloads the machine learning libraries (Torch and Transformers).*

### 6. Run the Application
Start the server with:
```bash
python app.py
```

### 7. Access the System
Once the server starts, open your browser and go to:
[http://127.0.0.1:5000/](http://127.0.0.1:5000/)

---
**Note:** On the first prediction, the system will download the AI model from HuggingFace (approx. 350MB). This will only happen once.