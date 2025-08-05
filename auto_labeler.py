import os
from ultralytics import YOLO

# --- Configuration ---
# Parent directory where your curated animal folders are
BASE_IMAGE_DIR = os.path.join('data', 'raw')

# The single, unified folder where all new .txt label files will be saved
OUTPUT_LABEL_DIR = os.path.join(BASE_IMAGE_DIR, 'final_labels')

# Define our class mapping and the pre-trained classes to look for
CLASS_CONFIG = {
    'koala_final': {'id': 0, 'look_for': [21, 77]},  # class 0: Koala -> look for bear, teddy bear
    'wombat_final': {'id': 1, 'look_for': [21]},  # class 1: Wombat -> look for bear
    'tasmanian_devil_final': {'id': 2, 'look_for': [16, 21]}  # class 2: Tasmanian Devil -> look for dog, bear
}

# --- Main Logic ---

print("Starting Multi-Class Auto-Labeler...")

# 1. Load the pre-trained YOLOv8 model
print("Loading YOLOv8m model...")
model = YOLO('yolov8m.pt')
print("Model loaded.")

# 2. Create the main output directory for labels
os.makedirs(OUTPUT_LABEL_DIR, exist_ok=True)

# 3. Process each animal folder defined in the config
total_images = 0
total_labels_created = 0

for folder_name, config in CLASS_CONFIG.items():
    input_dir = os.path.join(BASE_IMAGE_DIR, folder_name)
    class_id_to_assign = config['id']
    target_coco_classes = config['look_for']

    if not os.path.isdir(input_dir):
        print(f"\nWarning: Directory not found, skipping: {input_dir}")
        continue

    print("-" * 30)
    print(f"Processing folder: '{folder_name}' | Assigning Class ID: {class_id_to_assign}")

    image_files = [f for f in os.listdir(input_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    folder_success_count = 0
    total_images += len(image_files)

    for image_file in image_files:
        image_path = os.path.join(input_dir, image_file)

        # Run YOLO model
        results = model(image_path, verbose=False)

        # Prepare label file path (all go to the same output folder)
        label_filename = os.path.splitext(image_file)[0] + '.txt'
        label_path = os.path.join(OUTPUT_LABEL_DIR, label_filename)

        found_box = False
        with open(label_path, 'w') as f:
            for box in results[0].boxes:
                coco_class = int(box.cls[0])

                # Check if the detected object is one we're looking for
                if coco_class in target_coco_classes:
                    xywhn = box.xywhn[0]
                    f.write(f"{class_id_to_assign} {xywhn[0]} {xywhn[1]} {xywhn[2]} {xywhn[3]}\n")
                    found_box = True
                    # We take the first match and stop, to avoid multiple boxes if e.g. a bear and a dog are detected
                    break

        if found_box:
            folder_success_count += 1
        else:
            # Clean up empty file if no box was found
            os.remove(label_path)

    print(f"  -> Found labels for {folder_success_count} / {len(image_files)} images.")
    total_labels_created += folder_success_count

print("=" * 30)
print("\n--- MULTI-CLASS AUTO-LABELING COMPLETE ---")
print(f"Processed a total of {total_images} images.")
print(f"Successfully generated label files for {total_labels_created} images.")
print(f"Labels are located in: '{OUTPUT_LABEL_DIR}'")