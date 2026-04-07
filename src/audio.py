import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wavfile
import io
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config.settings import (
    SAMPLE_RATE, CHANNELS, CHUNK_SIZE,
    VAD_THRESHOLD, VAD_SILENCE_TIMEOUT, VAD_MIN_SPEECH_DURATION,
    AUDIO_DEVICE,
)


def list_devices():
    """Print all available audio devices."""
    print(sd.query_devices())


def get_rms(audio_chunk):
    """Calculate RMS (volume level) of an audio chunk."""
    return np.sqrt(np.mean(np.square(audio_chunk)))


def record_until_silence(device=AUDIO_DEVICE, on_speech_start=None):
    """Listen continuously and record when speech is detected.

    Returns WAV file bytes when speech followed by silence is captured,
    or None if interrupted.
    """
    chunks_per_sec = SAMPLE_RATE // CHUNK_SIZE
    min_speech_chunks = int(VAD_MIN_SPEECH_DURATION * chunks_per_sec)
    silence_limit_chunks = int(VAD_SILENCE_TIMEOUT * chunks_per_sec)

    speech_chunks = 0
    silence_chunks = 0
    recording = False
    frames = []

    print("Listening... (Ctrl+C to stop)")

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS,
                        blocksize=CHUNK_SIZE, device=device,
                        dtype="float32") as stream:
        while True:
            data, _ = stream.read(CHUNK_SIZE)
            rms = get_rms(data)

            if not recording:
                if rms > VAD_THRESHOLD:
                    speech_chunks += 1
                    if speech_chunks >= min_speech_chunks:
                        recording = True
                        silence_chunks = 0
                        frames = [data.copy()]
                        print(">> Recording started")
                        if on_speech_start:
                            on_speech_start()
                else:
                    speech_chunks = 0
            else:
                frames.append(data.copy())
                if rms < VAD_THRESHOLD:
                    silence_chunks += 1
                    if silence_chunks >= silence_limit_chunks:
                        print(">> Recording stopped (silence detected)")
                        break
                else:
                    silence_chunks = 0

    audio_data = np.concatenate(frames, axis=0)
    return numpy_to_wav_bytes(audio_data)


def numpy_to_wav_bytes(audio_data):
    """Convert a numpy float32 array to WAV file bytes."""
    int16_data = np.clip(audio_data * 32767, -32768, 32767).astype(np.int16)
    buf = io.BytesIO()
    wavfile.write(buf, SAMPLE_RATE, int16_data)
    buf.seek(0)
    return buf.read()


def play_audio_bytes(audio_bytes, device=AUDIO_DEVICE):
    """Play WAV audio bytes through the speaker output."""
    buf = io.BytesIO(audio_bytes)
    rate, data = wavfile.read(buf)
    if data.dtype == np.int16:
        data = data.astype(np.float32) / 32767.0
    sd.play(data, samplerate=rate, device=device)
    sd.wait()


def play_wav_file(path, device=AUDIO_DEVICE):
    """Play a WAV file through the speaker output."""
    rate, data = wavfile.read(path)
    if data.dtype == np.int16:
        data = data.astype(np.float32) / 32767.0
    sd.play(data, samplerate=rate, device=device)
    sd.wait()


# --- CLI test mode ---
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Chad Radio audio test tool")
    parser.add_argument("--devices", action="store_true", help="List audio devices")
    parser.add_argument("--monitor", action="store_true", help="Show live RMS levels")
    parser.add_argument("--record", type=str, metavar="FILE", help="Record speech to WAV file")
    parser.add_argument("--play", type=str, metavar="FILE", help="Play a WAV file")
    parser.add_argument("--device", type=str, default=None, help="Audio device name or index")
    args = parser.parse_args()

    dev = int(args.device) if args.device and args.device.isdigit() else args.device

    if args.devices:
        list_devices()

    elif args.monitor:
        print("Live RMS levels (Ctrl+C to stop):")
        print(f"  Threshold: {VAD_THRESHOLD}")
        try:
            with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS,
                                blocksize=CHUNK_SIZE, device=dev,
                                dtype="float32") as stream:
                while True:
                    data, _ = stream.read(CHUNK_SIZE)
                    rms = get_rms(data)
                    bar = "#" * int(rms * 200)
                    marker = " <<< SPEECH" if rms > VAD_THRESHOLD else ""
                    print(f"\r  RMS: {rms:.4f} |{bar:<40}|{marker}    ", end="", flush=True)
        except KeyboardInterrupt:
            print("\nDone.")

    elif args.record:
        print(f"Will save recording to: {args.record}")
        wav_bytes = record_until_silence(device=dev)
        if wav_bytes:
            with open(args.record, "wb") as f:
                f.write(wav_bytes)
            print(f"Saved {len(wav_bytes)} bytes to {args.record}")

    elif args.play:
        print(f"Playing: {args.play}")
        play_wav_file(args.play, device=dev)
        print("Done.")

    else:
        parser.print_help()
