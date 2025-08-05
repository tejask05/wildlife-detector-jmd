import os
import random
import shutil

print("Starting dataset split with CORRECTED paths...")

# --- CORRECTED Configuration ---
# This matches your folder structure from the screenshot.
IMAGE_SOURCE_DIR = os.path.join('data', 'raw')
LABEL_SOURCE_DIR = os.path.join(IMAGE_SOURCE_DIR, 'final_labels')  # <- CORRECTED

# These are the exact names of your image folders
ANIMAL_FOLDERS = ['koala_final', 'tasmanian_devil_final', 'wombat_final']  # <- CORRECTED

# The rest is the same.
DATASET_OUTPUT_DIR = os.path.join('data', 'processed', 'wildlife_dataset')
TRAIN_RATIO, VALID_RATIO = 0.7, 0.2

# --- Main Logic ---

# Clean the destination directory first to avoid old files
if os.path.exists(DATASET_OUTPUT_DIR):
    shutil.rmtree(DATASET_OUTPUT_DIR)
    print("Removed old processed dataset. Starting fresh.")

for split in ['train', 'valid', 'test']:
    os.makedirs(os.path.join(DATASET_OUTPUT_DIR, 'images', split), exist_ok=True)
    os.makedirs(os.path.join(DATASET_OUTPUT_DIR, 'labels', split), exist_ok=True)
print("Created train/valid/test directory structure.")

total_files_moved = 0
for animal_folder in ANIMAL_FOLDERS:
    print(f"\nProcessing folder: '{animal_folder}'")

    source_image_path = os.path.join(IMAGE_SOURCE_DIR, animal_folder)

    if not os.path.isdir(source_image_path):
        print(f"  Warning: Directory not found, skipping: {source_image_path}")
        continue

    images = [f for f in os.listdir(source_image_path) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    random.shuffle(images)

    train_end = int(len(images) * TRAIN_RATIO)
    valid_end = int(len(images) * (TRAIN_RATIO + VALID_RATIO))
    train_images, valid_images, test_images = images[:train_end], images[train_end:valid_end], images[valid_end:]
    split_map = {'train': train_images, 'valid': valid_images, 'test': test_images}

    for split, image_list in split_map.items():
        print(f"  Copying {len(image_list)} images to '{split}' set.")
        for image_name in image_list:
            image_src = os.path.join(source_image_path, image_name)
            label_name = os.path.splitext(image_name)[0] + '.txt'
            label_src = os.path.join(LABEL_SOURCE_DIR, label_name)

            image_dest = os.path.join(DATASET_OUTPUT_DIR, 'images', split, image_name)
            label_dest = os.path.join(DATASET_OUTPUT_DIR, 'labels', split, label_name)

            if os.path.exists(label_src) and os.path.exists(image_src):
                shutil.copy2(image_src, image_dest)
                shutil.copy2(label_src, label_dest)
                total_files_moved += 1

print("\n--- DATASET SPLIT COMPLETE ---")
print(f"Your final structured dataset is ready in: '{DATASET_OUTPUT_DIR}'")
print(f"Total files moved: {total_files_moved}")