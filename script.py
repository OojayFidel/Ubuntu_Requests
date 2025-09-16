import requests
import os
import re
from urllib.parse import urlparse

# A set to store hashes of downloaded files to prevent duplicates by content
downloaded_file_hashes = set()
# The directory where images will be stored
IMAGE_DIR = "Fetched_Images"

def get_filename_from_headers(headers):
    """
    Extracts a filename from the Content-Disposition header, if available.
    """
    content_disposition = headers.get('content-disposition')
    if not content_disposition:
        return None
    
    # Use regex to find filename="xyz.jpg"
    fname = re.findall('filename="(.+)"', content_disposition)
    if fname:
        return fname[0]
    return None

def download_image(url):
    """
    Downloads a single image from a URL, performs safety checks,
    and saves it to the IMAGE_DIR.
    """
    try:
        print(f"\n-> Attempting to fetch from: {url}")
        
        # Use stream=True to avoid downloading the entire file into memory at once
        with requests.get(url, stream=True, timeout=10) as response:
            response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

            # --- Precaution 1: Check Content-Type header ---
            content_type = response.headers.get('content-type', '').lower()
            if 'image' not in content_type:
                print(f"✗ Warning: Content-Type is '{content_type}', not an image. Skipping.")
                return

            # --- Extract filename ---
            filename = get_filename_from_headers(response.headers)
            if not filename:
                # Fallback to parsing the URL path
                path = urlparse(url).path
                filename = os.path.basename(path) if path else "downloaded_image.jpg"
            
            filepath = os.path.join(IMAGE_DIR, filename)

            # --- Precaution 2: Prevent duplicate downloads by filename ---
            if os.path.exists(filepath):
                print(f"✓ Skipping: '{filename}' already exists.")
                return

            # --- Save the image chunk by chunk ---
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"✅ Successfully fetched: {filename}")
            print(f"✅ Image saved to: {filepath}")

    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP Error for {url}: {e}")
    except requests.exceptions.ConnectionError as e:
        print(f"✗ Connection Error for {url}: Could not connect.")
    except requests.exceptions.Timeout:
        print(f"✗ Timeout Error for {url}: The request timed out.")
    except requests.exceptions.RequestException as e:
        print(f"✗ General Error for {url}: {e}")

def main():
    """
    Main function to run the image fetcher program.
    """
    print("Welcome to the Ubuntu Image Fetcher 🤝")
    print("A tool for mindfully collecting images from the web\n")
    
    # Create the directory if it doesn't exist
    os.makedirs(IMAGE_DIR, exist_ok=True)
    
    # Challenge 1: Handle multiple URLs (comma-separated)
    urls_input = input("Please enter image URL(s), separated by commas: ")
    urls = [url.strip() for url in urls_input.split(',') if url.strip()]
    
    if not urls:
        print("No valid URLs entered. Exiting.")
        return
        
    for url in urls:
        download_image(url)
        
    print("\nConnection strengthened. Community enriched. ✨")

if __name__ == "__main__":
    main()