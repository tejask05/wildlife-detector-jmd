# webapp/context_analyzer.py
from ultralytics import YOLO
import streamlit as st


# Load a general-purpose, pre-trained YOLOv8 model.
# We use the small 'n' version because it's very fast.
# This model will be loaded once and cached.
@st.cache_resource
def load_secondary_model():
    try:
        model = YOLO('yolov8n.pt')
        return model
    except Exception as e:
        print(f"Warning: Could not load secondary YOLOv8n model: {e}")
        return None


secondary_model = load_secondary_model()

# Define classes that we consider threats or contextually important
CONTEXT_CLASSES_OF_INTEREST = {
    'person': 'Human Presence',
    'dog': 'Potential Predator'
    # We could add 'car', 'truck' etc. here later
}


def analyze_context(image, primary_detections):
    """
    Scans an image for secondary objects and analyzes interactions with primary detections.

    Args:
        image: The PIL Image object.
        primary_detections (list): A list of dictionaries, where each dict contains details
                                   of a koala, wombat, etc. found by the main model.
                                   e.g., [{'class_name': 'koala', ...}, ...]

    Returns:
        list: A list of strings describing the contextual findings.
    """
    if not secondary_model or not primary_detections:
        return []

    context_report = []

    # Run the secondary (YOLOv8n) model on the same image
    secondary_results = secondary_model(image, verbose=False)

    # Loop through all objects detected by the secondary model
    for box in secondary_results[0].boxes:
        detected_class_id = int(box.cls[0])
        detected_class_name = secondary_model.names.get(detected_class_id, 'unknown')

        # Check if this detected object is one of our "context classes of interest"
        if detected_class_name in CONTEXT_CLASSES_OF_INTEREST:
            confidence = float(box.conf[0])

            # If we find a context object with decent confidence, add it to our report.
            if confidence > 0.4:  # Use a reasonable confidence threshold
                context_type = CONTEXT_CLASSES_OF_INTEREST[detected_class_name]

                # Check for interactions. For now, we just report presence.
                # A more advanced version could check if bounding boxes overlap.
                report_line = f"**{context_type} Detected:** A `{detected_class_name}` was found in the scene with {confidence:.2f} confidence."
                context_report.append(report_line)

    return context_report