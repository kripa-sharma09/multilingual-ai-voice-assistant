
# Multilingual AI Voice Assistant

An AI-powered voice assistant that allows users to communicate through voice in multiple languages. It understands spoken questions, generates intelligent responses, and replies using speech.

## Features

- Voice-based interaction using a microphone
- AI-powered responses using Google Gemini
- Speech-to-text processing
- Text-to-speech responses
- Conversation history
- Simple Gradio user interface

## Supported Languages

- English
- Hindi
- Tamil
- Nepali
- Kannada
- Malayalam
- Telugu
- Bengali
- Marathi
- Gujarati
- French

## Technologies Used

- Python
- Google Gemini API
- Edge TTS
- Gradio

## Project Structure

```text
multilingual-ai-voice-assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .env.example
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/kripa-sharma09/multilingual-ai-voice-assistant
cd multilingual-ai-voice-assistant
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your Gemini API key

Set the `GEMINI_API_KEY` environment variable with your own Google Gemini API key.

Never share or upload your actual API key to GitHub.

### 4. Run the application

```bash
python app.py
```

## How It Works

1. The user records a voice message.
2. The audio is sent to Google Gemini for processing.
3. Gemini generates a response in the user's language.
4. Edge TTS converts the response into speech.
5. Gradio displays the conversation and plays the audio response.

## Future Improvements

- Offline voice recognition
- Local language models
- Offline text-to-speech
- Support for additional languages
- Improved multilingual conversation capabilities

## Author

Kripa Sharma M
