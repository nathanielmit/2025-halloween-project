import RPi.GPIO as GPIO
import time
import threading
import wave
import numpy as np

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

def pulse_glow_led(pin, min_dc=10, max_dc=40, step=1, delay=0.05):
    """
    Continuously pulse an LED between min and max brightness (duty cycle).
    Args:
        pin (int): GPIO pin number
        min_dc (int): Minimum duty cycle (brightness)
        max_dc (int): Maximum duty cycle
        step (int): Step size for duty cycle change
        delay (float): Delay between duty cycle changes
    """
    GPIO.setup(pin, GPIO.OUT)
    pwm = GPIO.PWM(pin, 100)  # 100Hz frequency
    pwm.start(min_dc)
    duty = min_dc
    increasing = True

    try:
        while True:
            pwm.ChangeDutyCycle(duty)
            if increasing:
                duty += step
                if duty >= max_dc:
                    increasing = False
            else:
                duty -= step
                if duty <= min_dc:
                    increasing = True
            time.sleep(delay)
    except KeyboardInterrupt:
        pass
    finally:
        pwm.stop()
        GPIO.cleanup(pin)


def flicker_with_audio(audio_path, pin, chunk_size=1024):
    """
    Flicker LED brightness based on audio amplitude while playing audio.
    Args:
        audio_path (str): Path to WAV audio file
        pin (int): GPIO pin number for LED
        chunk_size (int): Audio chunk size for analysis
    """
    GPIO.setup(pin, GPIO.OUT)
    pwm = GPIO.PWM(pin, 1000)  # Higher freq for smoother dimming
    pwm.start(0)

    try:
        wf = wave.open(audio_path, 'rb')
        sample_width = wf.getsampwidth()
        num_channels = wf.getnchannels()
        framerate = wf.getframerate()

        data = wf.readframes(chunk_size)

        while data:
            # Convert bytes to numpy array depending on sample width
            if sample_width == 2:
                fmt = np.int16
            elif sample_width == 4:
                fmt = np.int32
            else:
                fmt = np.uint8  # fallback

            audio_chunk = np.frombuffer(data, dtype=fmt)

            # If stereo, take one channel
            if num_channels == 2:
                audio_chunk = audio_chunk[::2]

            # Calculate RMS amplitude, scale to 0-100 for duty cycle
            rms = np.sqrt(np.mean(np.square(audio_chunk)))
            duty = min(max(int((rms / 32768) * 100 * 3), 0), 100)  # Amplify flicker a bit

            pwm.ChangeDutyCycle(duty)

            # Sleep based on chunk size and sample rate
            time.sleep(chunk_size / framerate)

            data = wf.readframes(chunk_size)

        pwm.ChangeDutyCycle(0)
    finally:
        pwm.stop()
        GPIO.cleanup(pin)

