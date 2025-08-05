import pandas as pd
import os
from datetime import datetime

LOG_FILE = "detection_log.csv"


def initialize_log():
    """Creates the log file with headers if it doesn't exist."""
    if not os.path.exists(LOG_FILE):
        df = pd.DataFrame(columns=["timestamp", "species", "confidence", "camera_id"])
        df.to_csv(LOG_FILE, index=False)


def log_detection(species, confidence, camera_id="webcam_01"):
    """Appends a new detection to the log file."""
    # Ensure the log file is initialized
    initialize_log()

    # Create a new DataFrame for the single detection
    new_log = pd.DataFrame([{
        "timestamp": datetime.now(),
        "species": species,
        "confidence": confidence,
        "camera_id": camera_id
    }])

    # Append to the CSV file without writing the header again
    new_log.to_csv(LOG_FILE, mode='a', header=False, index=False)


def load_log_data():
    """Loads the entire detection log into a DataFrame."""
    if not os.path.exists(LOG_FILE):
        # If no log exists, return an empty DataFrame with the correct columns
        return pd.DataFrame(columns=["timestamp", "species", "confidence", "camera_id"])

    log_df = pd.read_csv(LOG_FILE)
    # Convert timestamp column to datetime objects for proper plotting
    log_df['timestamp'] = pd.to_datetime(log_df['timestamp'])
    return log_df