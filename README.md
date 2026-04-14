# Categorized Cloud Data Manager

A fast, highly structured cloud file manager built with Python, Streamlit, and Cloudinary. This dashboard allows you to instantly upload multiple files, assign them to specific categories (e.g., General, Educational, College, Job, Personal), and dynamically render them directly in a visual grid completely sandboxed within Cloudinary.

## Features Let
* **Instant Visual Data Catalog:** Visually see your files via high-res image thumbnails instead of reading rows of raw file link names.
* **Auto-fetching & Sorting:** Catalog dynamically retrieves the latest uploaded assets directly from Cloudinary natively.
* **Smart Sandboxing:** All uploads map tightly to `Capstone_Cloud_Manager/category` to prevent pollution of existing Cloudinary backend accounts.
* **Strict Validation Size:** In-app safety checks to enforce Cloudinary limits (Images <10MB, Videos <100MB) before network transit. 
* **PDF Bypass Native Delivery:** Implements dynamic PDF fallback mechanisms and force downloads natively bypassing common browser XSS Security restrictions.

## Quickstart Guide

1. Clone the repository and navigate inside:
   ```bash
   git clone https://github.com/your-username/cloud-data-manager.git
   cd cloud-data-manager
   ```

2. Create a virtual environment and install requirements:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Setup your environment variables:
   Copy the example file and populate it with your Cloudinary API credentials.
   ```bash
   cp .env.example .env
   ```

4. Run the application locally:
   ```bash
   streamlit run app.py
   ```

## Requirements
* `streamlit`
* `cloudinary`
* `python-dotenv`
* `pandas`
* `requests`
