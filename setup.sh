#!/bin/bash
set -e

echo "Updating system packages..."
sudo apt-get update -y
sudo apt-get upgrade -y

echo "Installing system dependencies..."
sudo apt-get install -y \
  python3-pip \
  python3-venv \
  alsa-utils \
  libatlas-base-dev \
  libportaudio2 \
  portaudio19-dev \
  ffmpeg \
  sox \
  git \
  wget

echo "Installing Python dependencies..."
python3 -m pip install --upgrade pip

pip3 install --no-cache-dir \
  numpy \
  sounddevice \
  soundfile \
  openai \
  python-dotenv \
  RPi.GPIO \
  elevenlabs

echo "Setup complete!"

