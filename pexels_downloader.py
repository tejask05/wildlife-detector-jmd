import os
import requests

# --- Configuration ---
# PASTE YOUR PEXELS API KEY HERE (LOCALLY ON YOUR COMPUTER)
API_KEY = "7EDBjec3olFl57s7AZRkqWqLKuAKvv6JEcX5o2QtmfS8yloSpB6A7dBA"  # Replace with your key

# Define our animals and how many images we want for each
QUERIES = {
    'wombat wildlife': 100,
    'tasmanian devil wildlife': 100,
    'koala wildlife': 50  # Topping up the koalas
}

# Define where the new images will be saved
BASE_OUTPUT_DIR = os.path.join('data', 'raw')

HEADERS = {'Authorization': API_KEY}
SEARCH_URL = 'https://api.pexels.com/v1/search'

# --- Main Downloader Logic ---

print("Starting high-quality download from Pexels...")

if "YOUR_API_KEY_HERE" in API_KEY:
    print("\n--- ERROR ---")
    print("Please paste your Pexels API Key into the script before running.")
    exit()

for query, num_images in QUERIES.items():
    print("-" * 30)
    print(f"Searching for {num_images} high-quality photos of: '{query}'")

    page = 1
    per_page = 80
    downloaded_count = 0

    # Use the search query to create a clean folder name
    animal_folder_name = query.split()[0] + '_final'  # e.g., 'wombat_final'
    output_path = os.path.join(BASE_OUTPUT_DIR, animal_folder_name)
    os.makedirs(output_path, exist_ok=True)
    print(f"Images will be saved in: '{output_path}'")

    while downloaded_count < num_images:
        params = {'query': query, 'per_page': per_page, 'page': page}
        response = requests.get(SEARCH_URL, headers=HEADERS, params=params)

        if response.status_code == 200:
            data = response.json()
            photos = data.get('photos', [])

            if not photos:
                print("No more photos found for this query.")
                break

            for photo in photos:
                if downloaded_count >= num_images:
                    break

                if photo['width'] > 1200:  # Simple quality filter
                    image_url = photo['src']['original']
                    try:
                        image_data = requests.get(image_url, timeout=20).content
                        filename = os.path.join(output_path, f"pexels_{photo['id']}.jpg")
                        # Check for duplicates before writing
                        if not os.path.exists(filename):
                            with open(filename, 'wb') as f:
                                f.write(image_data)
                            downloaded_count += 1
                            print(f"  Downloaded image {downloaded_count}/{num_images}...")
                    except Exception as e:
                        print(f"    - Could not download a file: {e}")

            page += 1
        else:
            print(f"Error fetching photos: {response.status_code} - {response.text}")
            break

print("\n--- PEXELS DOWNLOAD COMPLETE ---")