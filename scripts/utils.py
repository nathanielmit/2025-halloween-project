import os
import sounddevice as sd
import soundfile as sf
import openai
from elevenlabs import generate, save, set_api_key, Voices, Voice
import subprocess
from dotenv import load_dotenv

load_dotenv()

# Config
SAMPLE_RATE = 22050
AUDIO_PATH = "audio/responses/response.wav"

# Initialize ElevenLabs API key
set_api_key(os.getenv("ELEVENLABS_API_KEY"))

def listen_for_speech(duration=5):
    """
    Record audio from mic and save to a temporary WAV file.
    Returns a dict with 'filename' and 'transcript' (empty for now).
    """
    print(f"Recording for {duration} seconds...")
    recording = sd.rec(int(duration * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1)
    sd.wait()
    
    temp_path = "audio/prompts/input.wav"
    os.makedirs(os.path.dirname(temp_path), exist_ok=True)
    sf.write(temp_path, recording, SAMPLE_RATE)
    print(f"Saved recording to {temp_path}")

    # TODO: Add actual transcription here (Whisper or OpenAI API)
    transcript = transcribe_audio(temp_path)
    return {"filename": temp_path, "transcript": transcript}

def transcribe_audio(filepath):
    """
    Use OpenAI Whisper API to transcribe audio.
    """
    print("Transcribing audio...")
    with open(filepath, "rb") as f:
        result = openai.Audio.transcribe("whisper-1", f)
    text = result.get("text", "")
    print(f"Transcription: {text}")
    return text

def generate_response(prompt):
    """
    Generate a chat response from OpenAI GPT.
    """
    print(f"Generating GPT response for: {prompt}")
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",  # Use a model you have access to
        messages=[
            {"role": "system", "content": "You are a fun, spooky talking pumpkin that talks to kids on Halloween."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=150,
        temperature=0.8,
    )
    reply = response['choices'][0]['message']['content'].strip()
    print(f"GPT reply: {reply}")
    return reply

def text_to_speech(text, voice_name="Bella"):
    """
    Convert text to speech using ElevenLabs and save to WAV file.
    Returns path to the audio file.
    """
    print("Generating speech audio...")
    audio = generate(text=text, voice=voice_name, model="eleven_monolingual_v1")
    os.makedirs(os.path.dirname(AUDIO_PATH), exist_ok=True)
    save(audio, AUDIO_PATH)
    print(f"Saved speech audio to {AUDIO_PATH}")
    return AUDIO_PATH

def play_audio_file(path):
    """
    Play an audio WAV file using system command (aplay).
    """
    print(f"Playing audio file: {path}")
    subprocess.run(["aplay", path], check=True)

