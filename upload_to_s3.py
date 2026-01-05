import boto3
import os
import shutil
import time
from datetime import datetime
from dotenv import load_dotenv
from botocore.exceptions import NoCredentialsError

# Load environment variables (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
load_dotenv()

# --- Configuration ---
BUCKET_NAME = "edge-to-cloud-robotics-landing-s3"
LOCAL_BAGS_DIR = "/app/bags"
UPLOADED_DIR = os.path.join(LOCAL_BAGS_DIR, "uploaded")
RETENTION_DAYS = 7  # Automatically delete local files older than 7 days

# Initialize S3 Client
s3 = boto3.client(
    's3',
    endpoint_url=os.getenv('S3_ENDPOINT', 'http://192.168.0.190:9000')
)

def get_s3_key(filename):
    """
    Generates a structured S3 path (key) based on file content and date.
    Structure: <category>/<YYYY-MM-DD>/<filename>
    """
    date_prefix = datetime.now().strftime("%Y-%m-%d")
    name_lower = filename.lower()
    
    if "imu" in name_lower:
        category = "imu"
    elif "ultrasonic" in name_lower:
        category = "ultrasonic"
    elif "bno" in name_lower or "test" in name_lower:
        category = "recordings"  # Multi-sensor fusion/experiment data
    else:
        category = "misc"
        
    return f"{category}/{date_prefix}/{filename}"

def cleanup_local_storage():
    """Removes old files from the uploaded directory to save SD card space."""
    now = time.time()
    if not os.path.exists(UPLOADED_DIR):
        return

    print(f"🧹 Checking for files older than {RETENTION_DAYS} days...")
    for f in os.listdir(UPLOADED_DIR):
        file_path = os.path.join(UPLOADED_DIR, f)
        if os.stat(file_path).st_mtime < now - (RETENTION_DAYS * 86400):
            if os.path.isfile(file_path):
                os.remove(file_path)
                print(f"🗑️ Deleted expired local file: {f}")

def upload_files():
    """Scans the local directory and uploads new data files to S3."""
    if not os.path.exists(UPLOADED_DIR):
        os.makedirs(UPLOADED_DIR)

    files_to_process = [f for f in os.listdir(LOCAL_BAGS_DIR) 
                        if f.endswith(('.db3', '.mcap', '.parquet', '.yaml'))]

    if not files_to_process:
        print("📭 No new files found for synchronization.")
        return

    print(f"📦 Found {len(files_to_process)} file(s). Starting upload...")

    for filename in files_to_process:
        local_path = os.path.join(LOCAL_BAGS_DIR, filename)
        s3_key = get_s3_key(filename)

        try:
            print(f"🚀 Uploading: {filename} -> s3://{BUCKET_NAME}/{s3_key}")
            s3.upload_file(local_path, BUCKET_NAME, s3_key)
            
            # Move to uploaded folder upon success
            dest_path = os.path.join(UPLOADED_DIR, filename)
            shutil.move(local_path, dest_path)
            print(f"✅ Success! Moved to {UPLOADED_DIR}")

        except NoCredentialsError:
            print("❌ Error: AWS credentials not found.")
        except Exception as e:
            print(f"❌ Failed to upload {filename}: {str(e)}")

if __name__ == "__main__":
    print(f"--- Sync Started at {datetime.now().isoformat()} ---")
    upload_files()
    cleanup_local_storage()
    print("--- Sync Task Completed ---")
