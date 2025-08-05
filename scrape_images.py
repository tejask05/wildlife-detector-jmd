import os
from icrawler.builtin import BingImageCrawler

# --- Configuration ---
output_path = os.path.join('data', 'raw')
animal_folder = 'tasmanian_devil_final' # <-- CHANGE HERE
search_query = 'tasmanian devil wildlife photography' # <-- CHANGE HERE
number_of_images = 100

# --- Setup the Crawler with Quality Filters ---
bing_crawler = BingImageCrawler(
    storage={'root_dir': os.path.join(output_path, animal_folder)},
    downloader_threads=4,
    parser_threads=2
)

# --- DEFINE FILTERS for high quality ---
filters = dict(
    type='photo',
    size='large'
)

# --- Run the High-Quality Scraper ---
print(f"Executing HIGH-QUALITY strike for '{animal_folder}'...")

bing_crawler.crawl(
    keyword=search_query,
    filters=filters, # <-- APPLYING OUR FILTERS
    max_num=number_of_images
)

print("\n--- HIGH-QUALITY TASMANIAN DEVIL STRIKE COMPLETE ---")