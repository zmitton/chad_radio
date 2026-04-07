import sys
import os
import io

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config.settings import (
    OPENAI_API_KEY, WHISPER_MODEL, CHAT_MODEL,
    TTS_MODEL, TTS_VOICE, SYSTEM_PROMPT_PATH,
)

from openai import OpenAI

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(api_key=OPENAI_API_KEY)
    return _client


def _load_system_prompt():
    if os.path.exists(SYSTEM_PROMPT_PATH):
        with open(SYSTEM_PROMPT_PATH) as f:
            return f.read().strip()
    return "You are a helpful radio operator."


def transcribe(wav_bytes):
    """Send WAV audio bytes to Whisper, return transcribed text."""
    client = _get_client()
    audio_file = io.BytesIO(wav_bytes)
    audio_file.name = "recording.wav"
    result = client.audio.transcriptions.create(
        model=WHISPER_MODEL,
        file=audio_file,
    )
    return result.text


def get_response(user_text, conversation_history=None):
    """Send text to Chat API with the radio persona, return response text."""
    client = _get_client()
    messages = [{"role": "system", "content": _load_system_prompt()}]
    if conversation_history:
        messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_text})

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
    )
    return response.choices[0].message.content


def text_to_speech(text):
    """Convert text to speech audio bytes (WAV) via OpenAI TTS."""
    client = _get_client()
    response = client.audio.speech.create(
        model=TTS_MODEL,
        voice=TTS_VOICE,
        input=text,
        response_format="wav",
    )
    return response.content


def process_audio(wav_bytes):
    """Full pipeline: transcribe → chat → TTS. Returns (transcript, reply_text, reply_wav_bytes)."""
    transcript = transcribe(wav_bytes)
    print(f"[AI] Heard: {transcript}")

    reply_text = get_response(transcript)
    print(f"[AI] Reply: {reply_text}")

    reply_audio = text_to_speech(reply_text)
    return transcript, reply_text, reply_audio


# --- CLI test mode ---
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Chad Radio AI test tool")
    parser.add_argument("wav_file", nargs="?", help="WAV file to process through the full pipeline")
    parser.add_argument("--transcribe", type=str, metavar="FILE", help="Transcribe a WAV file only")
    parser.add_argument("--tts", type=str, metavar="TEXT", help="Generate speech from text")
    parser.add_argument("--chat", type=str, metavar="TEXT", help="Get a chat response from text")
    args = parser.parse_args()

    if args.wav_file:
        print(f"Processing: {args.wav_file}")
        with open(args.wav_file, "rb") as f:
            wav_bytes = f.read()
        transcript, reply_text, reply_audio = process_audio(wav_bytes)
        out_path = args.wav_file.replace(".wav", "_reply.wav")
        with open(out_path, "wb") as f:
            f.write(reply_audio)
        print(f"Reply audio saved to: {out_path}")

    elif args.transcribe:
        with open(args.transcribe, "rb") as f:
            wav_bytes = f.read()
        print(f"Transcript: {transcribe(wav_bytes)}")

    elif args.tts:
        audio = text_to_speech(args.tts)
        out_path = "tts_output.wav"
        with open(out_path, "wb") as f:
            f.write(audio)
        print(f"Saved to: {out_path}")

    elif args.chat:
        print(f"Response: {get_response(args.chat)}")

    else:
        parser.print_help()
