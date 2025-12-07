import os
import time
from azure.cognitiveservices.vision.computervision import ComputerVisionClient
from azure.cognitiveservices.vision.computervision.models import OperationStatusCodes
from msrest.authentication import CognitiveServicesCredentials
from pdf2image import convert_from_path
from PIL import Image
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Azure credentials from environment variables
subscription_key = os.getenv('AZURE_VISION_SUBSCRIPTION_KEY')
endpoint = os.getenv('AZURE_VISION_ENDPOINT')

if not subscription_key or not endpoint:
    raise ValueError(
        "Azure credentials not found. Please set AZURE_VISION_SUBSCRIPTION_KEY and "
        "AZURE_VISION_ENDPOINT in your .env file."
    )

computervision_client = ComputerVisionClient(
    endpoint, CognitiveServicesCredentials(subscription_key)
)

# Paths
input_pdf = "data/Handwritten/lecture 08-09_interpolation.pdf"
temp_img_dir = "temp_images"
output_dir = "docs/Handwritten"
output_file = os.path.join(output_dir, "handwritten_notes.txt")

# Make directories if they don’t exist
os.makedirs(temp_img_dir, exist_ok=True)
os.makedirs(output_dir, exist_ok=True)

# Step 1: Convert PDF to images (only once)
pages = convert_from_path(input_pdf, 300, output_folder=temp_img_dir)
print(f"🔄 Converted {len(pages)} pages to images")

# Save the images as JPEGs
image_files = []
for i, page in enumerate(pages):
    img_path = os.path.join(temp_img_dir, f"page_{i+1}.jpg")
    page.save(img_path, "JPEG")
    image_files.append(img_path)

# Function to perform OCR and return text
def ocr_image(filepath, retries=3, delay=15):
    for attempt in range(retries):
        try:
            with open(filepath, "rb") as image_stream:
                read_response = computervision_client.read_in_stream(image_stream, raw=True)

            operation_location = read_response.headers["Operation-Location"]
            operation_id = operation_location.split("/")[-1]

            while True:
                result = computervision_client.get_read_result(operation_id)
                if result.status not in [OperationStatusCodes.running, OperationStatusCodes.not_started]:
                    break
                time.sleep(1)

            page_text = ""
            if result.status == OperationStatusCodes.succeeded:
                for page in result.analyze_result.read_results:
                    for line in page.lines:
                        page_text += line.text + "\n"
            return page_text

        except Exception as e:
            if "Too Many Requests" in str(e) and attempt < retries - 1:
                print(f"⏳ Rate limit hit. Retrying in {delay} seconds... (Attempt {attempt+1}/{retries})")
                time.sleep(delay)
            else:
                raise e


# Step 2: Transcribe each image
# 🔁 Create the output file if it doesn't exist
if not os.path.exists(output_file):
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("")

# Process each page with skip logic
for idx, img_path in enumerate(image_files, 1):
    print(f"🔍 Processing page {idx}")

    # 🛑 Skip if already processed
    with open(output_file, "r", encoding="utf-8") as f:
        if f"--- Page {idx} ---" in f.read():
            print(f"✅ Skipping page {idx} (already processed)")
            continue

    # 🔠 OCR the image
    try:
        page_text = ocr_image(img_path)
        with open(output_file, "a", encoding="utf-8") as f:
            f.write(f"\n\n--- Page {idx} ---\n{page_text}")
        time.sleep(3)  # ⏱️ Delay to avoid rate limits
    except Exception as e:
        print(f"❌ Failed to process page {idx}: {e}")

print(f"\n✅ Transcription complete: {output_file}")
