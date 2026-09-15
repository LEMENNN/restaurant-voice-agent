import subprocess
import time

import numpy as np
import sounddevice as sd
import soundfile as sf

from faster_whisper import WhisperModel
from silero_vad import load_silero_vad, get_speech_timestamps, VADIterator

from agent.agent import RestaurantAgent


SAMPLE_RATE = 16000

INPUT_FILE = "input.wav"
OUTPUT_FILE = "response.wav"

PIPER_MODEL = "models/piper/fr_FR-tom-medium.onnx"


print("Chargement de Whisper...")

whisper = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8",
)

print("Whisper prêt.")

print("Chargement du VAD...")

vad_model = load_silero_vad()

print("VAD prêt.")

agent = RestaurantAgent()


def record_until_silence():

    print("\nEn attente de votre voix...")

    vad = VADIterator(
        vad_model,
        sampling_rate=SAMPLE_RATE,
        threshold=0.5,
        min_silence_duration_ms=800,
        speech_pad_ms=200,
    )

    audio_buffer = []

    speaking = False
    silence_after_speech = 0

    chunk_size = 512

    while True:

        audio = sd.rec(
            chunk_size,
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
        )

        sd.wait()

        audio = audio[:, 0]

        audio_buffer.extend(audio)

        result = vad(audio)

        if result is not None:

            if "start" in result:

                speaking = True
                silence_after_speech = 0

                print("\rParlez...", end="", flush=True)

            elif "end" in result:

                if speaking:
                    break

        elif speaking:

            silence_after_speech += chunk_size

            # Sécurité : 2 secondes de silence maximum
            if silence_after_speech >= SAMPLE_RATE * 2:
                break

    audio = np.array(audio_buffer, dtype=np.float32)

    sf.write(
        INPUT_FILE,
        audio,
        SAMPLE_RATE,
    )

    print("\nEnregistrement terminé.")

    

def transcribe():

    segments, _ = whisper.transcribe(
        INPUT_FILE,
        language="fr",
    )

    text = " ".join(
        segment.text
        for segment in segments
    ).strip()

    return text


def speak(text):

    subprocess.run(
        [
            "piper",
            "--model",
            PIPER_MODEL,
            "--output_file",
            OUTPUT_FILE,
        ],
        input=text,
        text=True,
        check=True,
    )

    subprocess.run(
        ["aplay", OUTPUT_FILE],
        check=True,
    )


while True:

    input("\nAppuyez sur Entrée pour parler...")

    record_until_silence()

    text = transcribe()

    if not text:
        print("Aucune parole détectée.")
        continue

    print(f"\nVous : {text}")

    response = agent.send_message(text)

    print(f"\nAgent : {response}")

    speak(response)