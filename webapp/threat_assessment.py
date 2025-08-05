# This is the code for: webapp/threat_assessment.py

def assess_threat_level(class_name, box, image_height):
    """
    Assesses the threat level for a detected object based on a set of rules.

    Args:
        class_name (str): The name of the detected class (e.g., 'koala').
        box (list): The bounding box coordinates in [x1, y1, x2, y2] format.
        image_height (int): The total height of the image being analyzed.

    Returns:
        tuple: A tuple containing two strings:
               - The threat level (e.g., "Low", "High").
               - A color associated with that level (e.g., "green", "red").
    """
    threat_level = "Low"  # Default threat level
    color = "green"  # Default color

    # --- Rule 1: Koala Road Crossing Threat ---
    # This rule checks if a koala is near the bottom of the frame.
    if class_name == 'koala':
        # The bottom of the bounding box is the 'y2' coordinate, which is box[3]
        box_bottom_y_coordinate = box[3]

        # We define a "threat zone" in the bottom 30% of the image.
        # The top of this zone starts at 70% of the image's height.
        threat_zone_start = image_height * 0.70

        # If the bottom of the koala's box is inside this threat zone...
        if box_bottom_y_coordinate > threat_zone_start:
            threat_level = "High"
            color = "red"

    # --- Future Rules (Examples) ---
    # We could easily add more rules here later. For example:
    # if class_name == 'tasmanian_devil' and some_other_condition:
    #     threat_level = "Medium"
    #     color = "orange"

    return threat_level, color