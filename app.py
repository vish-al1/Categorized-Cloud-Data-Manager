import streamlit as st
import cloudinary
import cloudinary.uploader
import cloudinary.api
import os
from dotenv import load_dotenv
import pandas as pd
import base64
import requests

# Load environment variables
load_dotenv(override=True)

# Configure Cloudinary
cloudinary.config(
    cloud_name=os.getenv('CLOUDINARY_CLOUD_NAME'),
    api_key=os.getenv('CLOUDINARY_API_KEY'),
    api_secret=os.getenv('CLOUDINARY_API_SECRET')
)

st.set_page_config(page_title="Cloud Data Manager", layout="wide")

# Professional Solid-Color CSS
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            background-color: #f4f7f6;
        }
        
        /* Central Alignment for Headers & Text */
        h1 {
            color: #2c3e50;
            text-align: center !important;
            font-weight: 700 !important;
            padding-bottom: 10px;
        }
        h2, h3 {
            color: #34495e;
            text-align: center !important;
            font-weight: 600;
        }
        p {
            text-align: center;
        }
        
        /* Professional Solid Buttons */
        .stButton>button {
            background-color: #0052cc;
            color: #ffffff;
            border: none;
            border-radius: 6px;
            padding: 0.6rem 2rem;
            font-weight: 600;
            transition: all 0.2s ease;
            width: 100%;
        }
        .stButton>button:hover {
            background-color: #0043a8;
            transform: translateY(-1px);
            box-shadow: 0 4px 10px rgba(0, 82, 204, 0.2);
            color: #ffffff;
        }
        
        /* Centered Tabs with Solid Colors */
        .stTabs [data-baseweb="tab-list"] {
            justify-content: center;
            gap: 15px;
            background-color: #ffffff;
            padding: 10px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            border: 1px solid #e0e6ed;
        }
        .stTabs [data-baseweb="tab"] {
            background-color: #ecf0f1;
            border-radius: 6px;
            color: #7f8c8d;
            font-weight: 600;
        }
        .stTabs [aria-selected="true"] {
            background-color: #2c3e50 !important;
            color: #ffffff !important;
        }
        
        /* Styled File Uploader */
        [data-testid="stFileUploadDropzone"] {
            border: 2px dashed #b3c0d1;
            border-radius: 12px;
            background-color: #ffffff;
            transition: all 0.2s ease;
            text-align: center;
        }
        [data-testid="stFileUploadDropzone"]:hover {
            border-color: #0052cc;
            background-color: #fbfdff;
        }
        
        /* Premium Card for Image Grid */
        .premium-card {
            background-color: #ffffff;
            border-radius: 12px;
            padding: 15px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
            text-align: center;
            border: 1px solid #e0e6ed;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            margin-bottom: 20px;
        }
        .premium-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 24px rgba(0,0,0,0.1);
        }
        .premium-card img {
            border-radius: 6px;
        }
    </style>
""", unsafe_allow_html=True)

st.title("📂 Categorized Cloud Data Manager")

PROJECT_ROOT = "Capstone_Cloud_Manager"

# Initialize Session State Keys for Form Resets
if 'uploader_key' not in st.session_state:
    st.session_state.uploader_key = 1
if 'upload_success' not in st.session_state:
    st.session_state.upload_success = False

tabs = st.tabs(["📤 Upload Data", "🗂️ Data Catalog"])

CATEGORIES = ["General", "Educational", "College", "Job", "Personal"]

with tabs[0]:
    st.header("Upload Files")
    
    if st.session_state.upload_success:
        st.success("✅ Files successfully uploaded and cache cleared!")
        st.session_state.upload_success = False # Reset flag for next time
    
    category = st.selectbox("Assign Category:", CATEGORIES)
    uploaded_files = st.file_uploader("Choose files to upload", accept_multiple_files=True, key=f"uploader_{st.session_state.uploader_key}")
    
    if st.button("Upload to Cloud"):
        if not uploaded_files:
            st.warning("Please select files to upload.")
        elif not os.getenv('CLOUDINARY_CLOUD_NAME'):
            st.error("Cloudinary credentials not found in .env file!")
        else:
            with st.spinner("Uploading to Cloudinary..."):
                files_processed = 0
                for idx, file in enumerate(uploaded_files):
                    # --- Size Validation Logic ---
                    file_ext = file.name.split('.')[-1].lower() if '.' in file.name else ''
                    size_mb = file.size / (1024 * 1024)
                    
                    if file_ext in ['mp4', 'mov', 'webm', 'ogg']:
                        if size_mb > 100.0:
                            st.error(f"❌ '{file.name}' is {size_mb:.1f}MB. Cloudinary Video limit is 100MB.")
                            continue
                    elif file_ext in ['png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp']:
                        if size_mb > 10.0:
                            st.error(f"❌ '{file.name}' is {size_mb:.1f}MB. Cloudinary Image limit is 10MB.")
                            continue
                    else: # PDF, txt, raw documents
                        if size_mb > 10.0:
                            st.error(f"❌ '{file.name}' is {size_mb:.1f}MB. Cloudinary Raw File limit is 10MB.")
                            continue
                    
                    try:
                        # Cloudinary Upload inside the sandbox root folder
                        response = cloudinary.uploader.upload(
                            file, 
                            folder=f"{PROJECT_ROOT}/{category}",
                            resource_type="auto"
                        )
                        files_processed += 1
                        with st.expander(f"Metadata: {file.name}"):
                            st.json({
                                "File Name": file.name,
                                "Category": category,
                                "Public ID": response.get('public_id'),
                                "Secure URL": response.get('secure_url')
                            })
                    except Exception as e:
                        st.error(f"Error uploading {file.name}: {e}")
                
                # Cleanup cache if any files succeeded
                if files_processed > 0:
                    st.session_state.upload_success = True
                    st.session_state.uploader_key += 1
                    st.rerun()

with tabs[1]:
    st.header("Data Catalog & Registry")
    
    st.markdown("Select a category below to natively fetch the latest files directly from that Cloudinary folder.")
    filter_category = st.selectbox("Select Category to Fetch:", ["All"] + CATEGORIES)
    
    if not os.getenv('CLOUDINARY_CLOUD_NAME'):
        st.error("Cloudinary credentials not found in .env file!")
    else:
        try:
            with st.spinner("Fetching registry from Cloudinary..."):
                # Use prefix to natively query ONLY this project's scoped assets
                if filter_category == "All":
                    response = cloudinary.api.resources(type="upload", prefix=f"{PROJECT_ROOT}/", max_results=6) # Enforce maximum 6 on 'All' view
                else:
                    response = cloudinary.api.resources(type="upload", prefix=f"{PROJECT_ROOT}/{filter_category}/", max_results=50)
                    
                resources = response.get("resources", [])
                
                # Sort to show the latest uploads at the top
                resources.sort(key=lambda x: x.get('created_at', ''), reverse=True)
                
                filtered_resources = []
                for res in resources:
                    public_id = res.get('public_id') 
                    raw_folder = res.get('folder', 'General/Uncategorized')
                    clean_category = raw_folder.replace(f"{PROJECT_ROOT}/", "").replace(PROJECT_ROOT, "Root")
                    
                    secure_url = res.get('secure_url')
                    format_type = res.get('format', 'unknown').lower()
                    created_at = res.get('created_at', '').replace('T', ' ').replace('Z', '')
                    
                    # Extract friendly file name
                    file_name = public_id.split('/')[-1] if '/' in public_id else public_id
                    
                    # Pre-compute thumbnail and action link
                    preview_url = None
                    action_link = secure_url
                    
                    if format_type in ['png', 'jpg', 'jpeg', 'gif', 'webp']:
                        preview_url, _ = cloudinary.utils.cloudinary_url(public_id, width=400, crop="limit", secure=True)
                    elif format_type == 'pdf':
                        # PDF Thumbnail + PDF Enforced Link
                        preview_url, _ = cloudinary.utils.cloudinary_url(public_id, format="jpg", width=400, crop="limit", secure=True)
                        pdf_direct_url, _ = cloudinary.utils.cloudinary_url(public_id, format="pdf", secure=True)
                        action_link = pdf_direct_url
                    elif format_type in ['mp4', 'mov', 'webm']:
                        # Video Thumbnail
                        preview_url, _ = cloudinary.utils.cloudinary_url(public_id, resource_type="video", format="jpg", width=400, crop="limit", secure=True)

                    # Formatted sizes
                    size_mb_str = f"{res.get('bytes', 0) / (1024 * 1024):.2f} MB"
                        
                    filtered_resources.append({
                        "File Name": file_name,
                        "Preview": preview_url,
                        "Open File": action_link,
                        "Category": clean_category,
                        "Format": format_type.upper(),
                        "Size": size_mb_str,
                        "Uploaded At": created_at
                    })
                
                if not filtered_resources:
                    st.info(f"No files found in category: {filter_category}")
                else:
                    st.success(f"Fetched {len(filtered_resources)} assets from Cloudinary!")
                    
                    # Render Beautiful Visual Data Grid with Clickable Image Cards
                    cols = st.columns(3)
                    for idx, res in enumerate(filtered_resources):
                        col = cols[idx % 3]
                        with col:
                            # If there is a preview available, render the large clickable image card
                            if res['Preview']:
                                st.markdown(
                                    f"""
                                    <div class="premium-card">
                                        <a href="{res['Open File']}" target="_blank" title="Click to open full file in new tab">
                                            <img src="{res['Preview']}" width="100%"/>
                                        </a>
                                    </div>
                                    """, 
                                    unsafe_allow_html=True
                                )
                            else:
                                st.markdown(f"*[No Preview Available - Click to Download {res['Format']}]({res['Open File']})*")
                                
                            st.caption(f"**Size:** {res['Size']} | **Date:** {res['Uploaded At']}")
                            st.markdown("---")
                    
        except Exception as e:
            st.error(f"Error fetching catalog: {e}")
