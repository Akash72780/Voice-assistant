import customtkinter as ctk
import speech_recognition as sr
from gtts import gTTS
import playsound
import os
import threading
import webbrowser
import pywhatkit
import google.generativeai as genai
# Set appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

genai.configure(api_key="GOOGLE-API-KEY")
model = genai.GenerativeModel('gemini-3-flash-preview')

class VoiceAssistant(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Multilingual AI Assistant")
        self.geometry("500x600")

        # Language Data
        self.langs = {
            "English": "en",
            "Hindi": "hi",
            "Bengali": "bn"
        }
        self.selected_lang = "en"

        self.setup_ui()

    def setup_ui(self):
        # Header
        self.label = ctk.CTkLabel(self, text="AI Voice Assistant", font=("Arial", 24, "bold"))
        self.label.pack(pady=20)

        # Language Selection
        self.lang_menu = ctk.CTkOptionMenu(self, values=list(self.langs.keys()), command=self.change_lang)
        self.lang_menu.pack(pady=10)

        # Conversation Box
        self.textbox = ctk.CTkTextbox(self, width=400, height=300)
        self.textbox.pack(pady=20)
        self.textbox.insert("0.0", "Assistant: Please select a language and click 'Listen'.\n")

        # Mic Button
        self.mic_button = ctk.CTkButton(self, text="🎤 Click to Speak", command=self.start_listening_thread)
        self.mic_button.pack(pady=20)

        # Status Label
        self.status_label = ctk.CTkLabel(self, text="Status: Ready", text_color="gray")
        self.status_label.pack(pady=5)

    def change_lang(self, choice):
        self.selected_lang = self.langs[choice]
        self.update_chat(f"System: Language changed to {choice}")

    def update_chat(self, text):
        self.textbox.insert("end", f"{text}\n")
        self.textbox.see("end")

    def speak(self, text):
        """TTS Logic"""
        tts = gTTS(text=text, lang=self.selected_lang, slow=False)
        filename = "temp_voice.mp3"
        tts.save(filename)
        playsound.playsound(filename)
        os.remove(filename)

    def start_listening_thread(self):
        """Runs the listener in a separate thread to prevent UI freezing"""
        thread = threading.Thread(target=self.process_voice)
        thread.start()

    def process_voice(self):
        recognizer = sr.Recognizer()
        self.status_label.configure(text="Status: Listening...", text_color="yellow")
        
        with sr.Microphone() as source:
            try:
                audio = recognizer.listen(source, timeout=5)
                self.status_label.configure(text="Status: Recognizing...", text_color="cyan")
                query = recognizer.recognize_google(audio, language=self.selected_lang)
                
                self.update_chat(f"You: {query}")
                self.handle_response(query)
                
            except Exception:
                self.update_chat("Assistant: Sorry, I didn't catch that.")
            
            self.status_label.configure(text="Status: Ready", text_color="gray")

    def handle_response(self, query):
        query = query.lower()
        self.status_label.configure(text="Status: Processing...", text_color="orange")

        # --- 1. Automation Logic (Opening Apps) ---
        if "open notepad" in query or "नोटपैड खोलो" in query or "নোটপ্যাড খোলো" in query:
            os.system("notepad")
            self.speak_and_update("Opening Notepad for you.")
            return

        elif "open chrome" in query or "क्रोम खोলো" in query or "ক্রোম খোলো" in query:
            # Standard path for Chrome, or just use webbrowser
            webbrowser.open("https://www.google.com")
            self.speak_and_update("Opening Google Chrome.")
            return

        # --- 2. Web Automation (YouTube/Search) ---
        elif "play" in query or "বাজাও" in query or "बजाओ" in query:
            song = query.replace("play", "").replace("বাজাও", "").replace("बजाओ", "")
            self.speak_and_update(f"Playing {song} on YouTube")
            pywhatkit.playonyt(song)
            return

        # --- 3. Fallback to Gemini AI for General Questions ---
        else:
            try:
                prompt = f"Answer briefly in {self.lang_menu.get()}: {query}"
                response = model.generate_content(prompt)
                ai_text = response.text
                self.speak_and_update(ai_text)
            except Exception as e:
                self.speak_and_update("I ran into an error connecting to my brain.")

    def speak_and_update(self, text):
        """Helper to update UI and Speak at once"""
        self.update_chat(f"Assistant: {text}")
        self.speak(text)

if __name__ == "__main__":
    app = VoiceAssistant()
    app.mainloop()