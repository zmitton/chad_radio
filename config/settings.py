import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Audio settings (USB audio adapter)
SAMPLE_RATE = 48000
CHANNELS = 1
CHUNK_SIZE = 1024
AUDIO_FORMAT = "float32"
# Set to None to use system default, or specify device name/index
# Run `python -m src.audio` to list available devices
AUDIO_DEVICE = None

# Voice Activity Detection
VAD_THRESHOLD = 0.02          # RMS threshold to detect speech
VAD_SILENCE_TIMEOUT = 2.0     # Seconds of silence before stopping recording
VAD_MIN_SPEECH_DURATION = 0.5 # Minimum seconds of speech to trigger recording

# PTT (Push-To-Talk) GPIO
PTT_GPIO_PIN = 17             # BCM pin number
PTT_SAFETY_TIMEOUT = 30       # Max seconds to hold PTT before auto-release
PTT_PRE_DELAY = 0.3           # Seconds to wait after PTT on before playing audio
PTT_POST_DELAY = 0.3          # Seconds to wait after audio before PTT off

# OpenAI model config
WHISPER_MODEL = "whisper-1"
CHAT_MODEL = "gpt-4o"
TTS_MODEL = "tts-1"
TTS_VOICE = "onyx"            # Options: alloy, echo, fable, onyx, nova, shimmer

# Paths
SYSTEM_PROMPT_PATH = os.path.join(os.path.dirname(__file__), "system_prompt.txt")
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
