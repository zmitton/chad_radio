# Chad Radio

**Making AI available over Ham Radio**

An AI-powered CB radio station running on a Raspberry Pi. It continuously listens for voice transmissions, transcribes them with OpenAI Whisper, generates a response with ChatGPT, converts it to speech with OpenAI TTS, and transmits the reply back over the air.

---

## System Architecture

### Hardware

- **Raspberry Pi** — runs the software, controls PTT via GPIO
- **USB Audio Adapter** — plugs into Pi USB, provides two 3.5mm jacks (mic in / speaker out)
- **Ham Radio Transceiver** — tuned to a CB station in SSB mode
- **Antenna** — permanent access point in Puerto Rico
- **Wiring:**
  - Pi USB adapter "speaker" out → (breadboard/circuitry) → transceiver LINE jack input (500-600 Ohm, 5 mV nominal)
  - Transceiver LINE jack output (300 mVp-p, 10k Ohm) → (breadboard/circuitry) → Pi USB adapter "mic" in
  - Pi GPIO pin → (opto-isolator or relay TBD) → transceiver PTT RCA jack (+5 VDC open, 2 mA closed)

### Software Pipeline

```
Radio RX audio → USB adapter → Pi mic input
  → Voice Activity Detection (RMS threshold)
  → Record until silence detected
  → OpenAI Whisper API (speech-to-text)
  → OpenAI Chat API (generate response, with radio persona/rules)
  → OpenAI TTS API (text-to-speech)
  → Activate PTT (GPIO)
  → Play audio → USB adapter → Radio TX
  → Deactivate PTT
```

### Software Modules

| Module | Purpose |
|---|---|
| `src/main.py` | Main loop — orchestrates the full pipeline |
| `src/audio.py` | Record from mic, play to speaker, VAD/silence detection |
| `src/ptt.py` | GPIO control for push-to-talk |
| `src/ai.py` | OpenAI Whisper (STT), Chat (response), TTS (speech) |
| `config/settings.py` | Audio thresholds, GPIO pins, API keys, device config |
| `config/system_prompt.txt` | Radio persona — CB/ham rules, operator personality |

### Key Libraries

- `sounddevice` — audio capture and playback via ALSA
- `numpy` / `scipy` — signal processing, RMS calculation
- `gpiozero` — GPIO control for PTT
- `openai` — Whisper, Chat Completions, TTS APIs
- `python-dotenv` — environment variable management

---

## Development Workflow

- Code is developed on a Mac using Claude Code, Maestro, and Cursor
- Pushed to the Pi via: `rsync -avzP ~/dev/chad_radio zac:~`
- SSH into the Pi: `ssh zac`

## Build Order (incremental, test at each step)

1. **Audio input** — detect and record audio on the Pi via USB adapter
2. **Audio output** — play audio back through the USB adapter
3. **PTT GPIO** — toggle a GPIO pin (test with LED before connecting to radio)
4. **OpenAI integration** — Whisper + Chat + TTS (can test with audio files)
5. **Full loop** — detect → record → transcribe → AI → TTS → PTT on → play → PTT off
6. **Connect to radio** — hook up to the actual transceiver and go live

## Running as a Service

- Systemd service for auto-start on boot
- Auto-restart on failure
- Logging of all conversational activity (received and transmitted)

## Future Enhancements

- GNU Radio integration for advanced signal processing
- Digital signal modes
- More sophisticated VAD algorithms

---

## Transceiver Reference (from manual)

**LINE Jack:** 3.5mm, 3-contact jack for low-level receiver audio output and voice audio input for transmission.
- OUTPUT: Peak signal level 300 mVp-p at 10k Ohm. Front panel AF knobs do not affect this jack.
- INPUT: Optimum impedance 500-600 Ohm, nominal input level 5 mV.

**PTT Jack:** RCA input jack for manual transmitter activation. Open-circuit voltage +5 VDC, closed-circuit current 2 mA.

---

## Contributing

Please feel free to make a pull request or open an issue to propose changes.

## License

This project is licensed under the MIT License.

Copyright (c) 2024 Chad Radio Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
