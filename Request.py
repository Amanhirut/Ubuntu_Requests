import requests
import os
import hashlib
from urllib.parse import urlparse

#Prevent Duplicate Downloads
def get_hash(content):
    return hashlib.sha256(content).hexdigest()

def main():
    print("Welcome to the Ubuntu Image Fetcher (Multi-URL Version)\n")

    urls = input("Enter image URLs (separated by spaces): ").split()
    os.makedirs("Fetched_Images", exist_ok=True)

    seen_hashes = set()

    for url in urls:
        try:
            response = requests.get(url, timeout=10, stream=True)
            response.raise_for_status()

            # Check headers
            content_type = response.headers.get("Content-Type", "")
            if "image" not in content_type:
                print(f"✗ Skipping {url} (not an image, type={content_type})")
                continue

            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > 10_000_000:  # 10 MB limit
                print(f"✗ Skipping {url} (file too large: {content_length} bytes)")
                continue

            content = response.content
            img_hash = get_hash(content)

            if img_hash in seen_hashes:
                print(f"✗ Duplicate skipped: {url}")
                continue

            seen_hashes.add(img_hash)

            # Filename handling
            filename = os.path.basename(urlparse(url).path) or f"image_{img_hash[:8]}.jpg"
            filepath = os.path.join("Fetched_Images", filename)

            with open(filepath, "wb") as f:
                f.write(content)

            print(f"✓ Saved {filename} from {url}")

        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error for {url}: {e}")
        except Exception as e:
            print(f"✗ Error for {url}: {e}")

if __name__ == "__main__":
    main()
