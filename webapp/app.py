import streamlit as st
from PIL import Image
import os
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
import av
from io import BytesIO
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase, RTCConfiguration

# --- Our Custom Modules (ensure they are all in the 'webapp' folder) ---
from log_manager import initialize_log, log_detection, load_log_data
from tts_manager import speak_alert
from threat_assessment import assess_threat_level
from context_analyzer import analyze_context, secondary_model  # Import our new analyzer
from ultralytics import YOLO

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Wildlife-Detector-JMD", page_icon="🐾", layout="wide", initial_sidebar_state="expanded")

# --- CHAMPION MODEL LOADING ---
MODEL_PATH = os.path.join(os.getcwd(), 'runs', 'detect', 'rtdetr_champion_resume', 'weights', 'best.pt')


@st.cache_resource
def load_main_model(path):
    if not os.path.exists(path):
        st.error(f"FATAL: Champion model file not found at: {path}");
        return None
    try:
        return YOLO(path)
    except Exception as e:
        st.error(f"Error loading champion model: {e}"); return None


main_model = load_main_model(MODEL_PATH)


# --- WEBCAM VIDEO PROCESSOR ---
class VideoProcessor(VideoProcessorBase):
    def __init__(self):
        self.conf_threshold = 0.5

    def update_threshold(self, new_threshold):
        self.conf_threshold = new_threshold

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_image()
        if not main_model: return frame
        results = main_model(img, conf=self.conf_threshold, verbose=False)
        annotated_image_array = results[0].plot()
        if len(results[0].boxes) > 0:
            for box in results[0].boxes:
                class_name = main_model.names.get(int(box.cls[0]), 'Unknown')
                log_detection(species=class_name, confidence=float(box.conf[0]), camera_id="webcam_live")
        return av.VideoFrame.from_ndarray(annotated_image_array, format="bgr24")


# --- MAIN APP LOGIC ---
def main():
    if main_model: st.sidebar.success("Champion RT-DETR model loaded!")
    if secondary_model: st.sidebar.success("Contextual YOLOv8 model loaded!")
    if not main_model or not secondary_model: st.sidebar.error("A model failed to load. Check terminal."); st.stop()

    st.title("Wildlife-Detector-JMD 🐨")
    st.markdown(
        "This application uses a multi-model AI system for advanced wildlife detection and contextual analysis.")
    st.divider()

    st.sidebar.title("Controls")
    app_mode = st.sidebar.radio("Choose a feature",
                                ["Image Analysis", "Live Webcam Feed", "Analytics Dashboard", "Spatial Heatmap",
                                 "Project Overview"])
    conf_threshold = st.sidebar.slider("Confidence Threshold", 0.0, 1.0, 0.5, 0.05)

    pages = {"Image Analysis": image_analysis_ui, "Live Webcam Feed": live_webcam_ui,
             "Analytics Dashboard": analytics_dashboard_ui, "Spatial Heatmap": spatial_heatmap_ui,
             "Project Overview": project_overview_ui}
    pages[app_mode](conf_threshold)


def image_analysis_ui(conf_threshold):
    st.header("Upload an Image for Analysis")
    uploaded_file = st.file_uploader("Choose a file...", type=["jpg", "jpeg", "png"])

    if uploaded_file:
        image = Image.open(uploaded_file)
        h, w = image.height, image.width
        col1, col2 = st.columns(2)
        with col1:
            st.image(image, "Uploaded Image")
        with col2:
            if st.button("Analyze Image", type="primary"):
                st.info("🔎 Running primary detection (RT-DETR)...")
                primary_results = main_model(image, conf=conf_threshold, verbose=False)
                annotated_image = primary_results[0].plot()
                st.image(annotated_image, "Primary Detection Result")

                num_detections = len(primary_results[0].boxes)
                if num_detections > 0:
                    st.success(f"Found {num_detections} target animal(s)!")
                    primary_detections_for_context = []
                    for box in primary_results[0].boxes:
                        class_name = main_model.names[int(box.cls[0])]
                        confidence = float(box.conf[0])
                        primary_detections_for_context.append({'class_name': class_name})
                        threat, color = assess_threat_level(class_name, box.xyxy[0].tolist(), h)
                        log_detection(species=class_name, confidence=confidence, camera_id="image_upload")
                        st.markdown(f"- Detected **{class_name}** with `{confidence:.2f}` confidence.")
                        st.markdown(f"&nbsp;&nbsp;↳ Threat: <font color='{color}'><b>{threat}</b></font>",
                                    unsafe_allow_html=True)
                        if threat == "High": speak_alert(f"Warning: High threat {class_name} detected.")
                    st.toast("Primary detections logged!")

                    st.divider()
                    st.info("🔬 Running contextual analysis (YOLOv8)...")
                    context_report = analyze_context(image, primary_detections_for_context)
                    if context_report:
                        st.subheader("Intelligence Report")
                        for line in context_report:
                            st.warning(line)
                            speak_alert("Warning: Additional contextual threat detected.")
                else:
                    st.warning("No target wildlife found with the current confidence threshold.")


def live_webcam_ui(conf_threshold):
    st.header("Live Webcam Feed")
    st.info("Click 'Start' to turn on your webcam. Real-time inference is active.")
    ctx = webrtc_streamer(key="webcam-streamer", video_processor_factory=VideoProcessor,
                          rtc_configuration=RTCConfiguration(
                              {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}))
    if ctx.video_processor: ctx.video_processor.update_threshold(conf_threshold)


def analytics_dashboard_ui(conf_threshold):
    st.header("Live Analytics Dashboard")
    df = load_log_data()
    if df.empty:
        st.info("Log is empty. Run detections to populate the dashboard.")
    else:
        st.dataframe(df.tail(20))
        st.subheader("Species Distribution")
        fig = px.pie(df, names='species', title='Detected Species Proportions')
        st.plotly_chart(fig, use_container_width=True)


def spatial_heatmap_ui(conf_threshold):
    st.header("Spatial Heatmap of Detections")
    st.markdown("Displays simulated locations of animal sightings across Australia.")
    placeholder_geo_data = {'species': ['koala', 'koala', 'wombat', 'tasmanian_devil'],
                            'lat': [-37.8, -33.8, -35.2, -42.8], 'lon': [144.9, 151.2, 149.1, 147.3]}
    df_geo = pd.DataFrame(placeholder_geo_data)
    m = folium.Map(location=[-25.2, 133.7], zoom_start=4)
    color_map = {'koala': 'blue', 'wombat': 'green', 'tasmanian_devil': 'red'}
    for _, row in df_geo.iterrows(): folium.CircleMarker((row.lat, row.lon), popup=row.species.title(),
                                                         color=color_map.get(row.species), fill=True).add_to(m)
    st_folium(m, use_container_width=True)


# In webapp/app.py

def project_overview_ui(conf_threshold):
    st.header("Project Overview")

    st.markdown("""
    This project, **Wildlife-Detector-JMD**, is a comprehensive, end-to-end system for the real-time detection of key Australian wildlife. 
    Developed by **Tejas**, it serves as a powerful demonstration of modern AI application development, culminating in a robust tool ready for a Master's in Australia application.
    """)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Core Technology 🛠️")
        st.markdown("""
        - **Primary Model:** RT-DETR (Real-Time Detection Transformer), custom-trained for high accuracy and speed.
        - **Secondary Model:** YOLOv8n, used for real-time contextual analysis of the environment.
        - **Frameworks:** PyTorch & the Ultralytics toolkit.
        - **Application:** A fully interactive web dashboard built with Streamlit.
        """)

    with col2:
        st.subheader("Key Features 🚀")
        st.markdown("""
        - **High-Accuracy Custom Detection:** The model is an expert in identifying Koalas, Wombats, and Tasmanian Devils.
        - **Real-Time Webcam Inference:** Demonstrates the model's high-speed (28-58 FPS) capabilities.
        - **Contextual Intelligence:** A multi-model pipeline that detects not only target animals but also potential environmental threats like dogs or human presence.
        - **Interactive Analytics:** A live dashboard visualizes the history of all logged detections.
        - **Automated Alerts:** A Text-to-Speech (TTS) engine provides audible warnings for high-threat situations.
        """)

    st.divider()

    st.subheader("Final Model Performance")
    st.markdown("The champion RT-DETR model achieved the following performance on the hold-out validation set:")

    metrics_data = {
        'Metric': ['mAP50-95 (Strict)', 'mAP50 (Standard)', 'Precision', 'Recall'],
        'Overall Score': ['65.9%', '78.0%', '79.7%', '74.9%']
    }
    metrics_df = pd.DataFrame(metrics_data)
    st.dataframe(metrics_df, hide_index=True, use_container_width=True)

    st.subheader("Future Work")
    st.markdown("""
    The next logical step is to adapt this system for real-world deployment on an edge device (like an NVIDIA Jetson), integrating it with solar-powered trail cameras and a cellular/LoRaWAN modem for remote field operation.
    """)


if __name__ == "__main__":
    initialize_log()
    main()