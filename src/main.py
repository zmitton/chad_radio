import sys
import os
import time
import logging
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config.settings import (
    PTT_PRE_DELAY, PTT_POST_DELAY, LOG_DIR, AUDIO_DEVICE,
)
from src.audio import record_until_silence, play_audio_bytes
from src.ptt import PTT
from src import ai

# Set up logging
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "chad_radio.log")),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("chad_radio")


def run():
    """Main loop: listen → record → transcribe → respond → transmit → repeat."""
    ptt = PTT()
    log.info("Chad Radio starting up...")
    log.info("Entering main loop. Waiting for transmissions.")

    try:
        while True:
            try:
                # Wait for someone to speak, record until they stop
                wav_bytes = record_until_silence(device=AUDIO_DEVICE)
                if not wav_bytes:
                    continue

                # Process through AI pipeline
                transcript, reply_text, reply_audio = ai.process_audio(wav_bytes)

                # Log the conversation
                log.info(f"RX: {transcript}")
                log.info(f"TX: {reply_text}")
                _log_conversation(transcript, reply_text)

                # Transmit the reply
                ptt.activate()
                time.sleep(PTT_PRE_DELAY)
                play_audio_bytes(reply_audio, device=AUDIO_DEVICE)
                time.sleep(PTT_POST_DELAY)
                ptt.deactivate()

            except KeyboardInterrupt:
                raise
            except Exception as e:
                log.error(f"Error in main loop: {e}", exc_info=True)
                time.sleep(1)  # Brief pause before retrying

    except KeyboardInterrupt:
        log.info("Shutting down...")
    finally:
        ptt.cleanup()
        log.info("Chad Radio stopped.")


def _log_conversation(transcript, reply):
    """Append conversation to the conversation log file."""
    log_path = os.path.join(LOG_DIR, "conversations.log")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_path, "a") as f:
        f.write(f"[{timestamp}] RX: {transcript}\n")
        f.write(f"[{timestamp}] TX: {reply}\n")
        f.write("---\n")


if __name__ == "__main__":
    run()
