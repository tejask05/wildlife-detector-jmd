import pyttsx3
import threading
import queue

class TTSManager:
    """
    A robust, thread-safe manager for pyttsx3 to work with Streamlit.
    This class ensures that each speech request is handled independently,
    avoiding the "run loop already started" error.
    """
    def __init__(self):
        self.speak_queue = queue.Queue()
        self.worker_thread = threading.Thread(target=self._process_queue, daemon=True)
        self.worker_thread.start()

    def _process_queue(self):
        """The worker thread's target. Continuously checks for and speaks text."""
        while True:
            text = self.speak_queue.get()
            if text is None: # A way to stop the thread if needed
                break
            try:
                # Initialize a fresh engine for each speak command
                engine = pyttsx3.init()
                engine.say(text)
                engine.runAndWait()
                engine.stop() # Ensure the engine is stopped properly
            except Exception as e:
                print(f"TTS Error: {e}")
            self.speak_queue.task_done()

    def speak(self, text):
        """Public method to add a text-to-speech request to the queue."""
        self.speak_queue.put(text)

# --- Singleton Instance ---
# We create one instance of the manager that the whole app can share.
tts_manager = TTSManager()

def speak_alert(text):
    """Convenience function to be called from the main app."""
    tts_manager.speak(text)