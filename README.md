# Wildlife-Detector-JMD

**Author:** Tejas  
**Project Status:** Completed

![Streamlit Application Screenshot](assets/app_screenshot.jpg)
*(Note: This image will display once you add a screenshot of the running application to the `assets/app_screenshot.jpg` path.)*

---

## 📋 Project Overview

Wildlife-Detector-JMD is a sophisticated, end-to-end AI application for the real-time detection of key Australian wildlife. Developed as a final year project and a portfolio piece for a Master's in Australia application, this system demonstrates a comprehensive skill set in modern AI, from data curation to model training and interactive application development.

The core of the project is a custom-trained **RT-DETR (Real-Time Detection Transformer)** model, which provides an optimal balance of speed and accuracy, making it suitable for both analytical and real-world deployment scenarios.

---

## 🚀 Key Features

This application goes beyond simple object detection to provide a full suite of intelligent features:

*   **High-Accuracy Custom Model:** The RT-DETR model was fine-tuned on a custom-built, high-quality dataset of over 700 images, achieving a **final mAP50-95 score of 65.9%** on the validation set for Koalas, Wombats, and Tasmanian Devils.
*   **Real-Time Webcam Inference:** Demonstrates the model's high-speed capabilities (**~58 FPS**) by processing live webcam feeds to perform detections in real-time.
*   **Multi-Page Streamlit Dashboard:** A polished and intuitive user interface built with Streamlit, featuring separate modules for different functionalities.
*   **Contextual Intelligence:** Employs a secondary YOLOv8 model to scan the environment for potential threats (like dogs or people) and generates an "Intelligence Report" about potential dangers to the detected wildlife.
*   **Rule-Based Threat Assessment:** An integrated module analyzes the position and type of detected animals to assess threat levels, such as a "High Threat" warning for a koala near the ground, simulating a road-crossing risk.
*   **Automated TTS Alerts:** A Text-to-Speech engine provides audible warnings for high-confidence or high-threat detections, making the system a true multi-modal monitoring tool.
*   **Live Analytics:** All detections are automatically logged to a CSV file and visualized on an interactive dashboard, showcasing species distribution and other key metrics.

---

## 🛠️ Technology Stack

*   **Primary AI Model:** RT-DETR (Real-Time Detection Transformer)
*   **Secondary AI Model:** YOLOv8n (for contextual analysis)
*   **Deep Learning Frameworks:** PyTorch, Ultralytics
*   **Web Application Framework:** Streamlit
*   **Data Visualization:** Plotly (for charts), Folium (for maps)
*   **Core Libraries:** OpenCV, Pandas, Pillow, `pyttsx3`, `streamlit-webrtc`

---

## ⚙️ Setup and Usage

To run this project locally, please follow these steps:

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/your-username/wildlife-detector-jmd.git
    cd wildlife-detector-jmd
    ```

2.  **Create and Activate a Virtual Environment:**
    ```bash
    python -m venv .venv
    # On Windows
    .\.venv\Scripts\activate
    # On macOS/Linux
    source .venv/bin/activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    
4.  **Run the Application:**
    *(Ensure all helper scripts like `log_manager.py` are in the `webapp` folder)*
    ```bash
    streamlit run webapp/app.py
    ```

*(Note: The trained model weights (`best.pt`) and the image dataset are not included in this repository due to their large size. To run the application, the `best.pt` file from a training run must be placed in the appropriate `runs/` directory as specified in `webapp/app.py`.)*