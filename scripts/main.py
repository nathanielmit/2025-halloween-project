import os
import time
import threading
from utils import listen_for_speech, generate_response, text_to_speech, play_audio_file
from led_controller import flicker_with_audio, pulse_glow_led

from dotenv import load_dotenv
load_dotenv()

GLOW_LED_PIN = 17       # GPIO pin for soft glow LED
SPEECH_LED_PIN = 27     # GPIO pin for bright flicker LED

def main():
    print("Talking Pumpkin is running. Say something spooky!")
    
    # Start glowing LED in background
    glow_thread = threading.Thread(target=pulse_glow_led, args=(GLOW_LED_PIN,), daemon=True)
    glow_thread.start()

    while True:
        print("\nListening...")
        audio_path = listen_for_speech()

        if not audio_path:
            print("No input detected.")
            continue

        print("Generating reply...")
        user_text = audio_path["transcript"]
        reply_text = generate_response(user_text)

        print(f"Pumpkin says: {reply_text}")

        print("Synthesizing speech...")
        tts_path = text_to_speech(reply_text)

        print("Speaking with LED flicker...")
        flicker_with_audio(tts_path, SPEECH_LED_PIN)
        time.sleep(1)  # Pause before next loop

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Shutting down...")

