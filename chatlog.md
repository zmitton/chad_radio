ok lets get started writing some software detailed in `2` and getting it running on the pi. first show how to get the python environment installed/setup and then what files and folders to create and how me how to install the packages needed (including the ones outlined in the readme)

# pi
sudo apt update
sudo apt install -y python3 python3-pip python3-venv

# locally
# Create project directory 
mkdir rpi_chatbot
cd rpi_chatbot

# Create virtual environment
python3 -m venv venv

# pi
# Activate virtual environment
source venv/bin/activate


# locally
# Create directories
mkdir src
mkdir config
mkdir tests

# Create initial files
touch src/__init__.py
touch src/audio_handler.py
touch src/chat_handler.py
touch src/main.py
touch config/settings.py
touch requirements.txt

# pi
# Install system dependencies first (required for PyAudio)
sudo apt install -y portaudio19-dev python3-all-dev

# locally
# Install Python packages
pip install -r requirements.txt