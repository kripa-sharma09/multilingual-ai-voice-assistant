# Multilingual AI Voice Assistant

An AI-powered multilingual voice assistant that allows users to communicate through voice in multiple languages. It understands spoken questions, generates intelligent responses using Google Gemini, and replies with speech using Edge TTS.

## Live Application

**Try the application:** https://multilingual-ai-voice-assistant-o4ke.onrender.com/

## Application Screenshot

![Multilingual AI Voice Assistant](screenshots/multilingual-ai.png)

## Features

- Voice-based interaction using a microphone
- AI-powered responses using Google Gemini
- Speech-to-text processing
- Text-to-speech responses using Edge TTS
- Multilingual conversation support
- Conversation history
- Simple and interactive Gradio user interface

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

| Technology | Purpose |
|---|---|
| Python | Application development |
| Google Gemini API | AI-powered response generation |
| Edge TTS | Text-to-speech conversion |
| Gradio | User interface |
| Render | Cloud deployment |

## Project Structure

```text
multilingual-ai-voice-assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
│
└── screenshots/
    └── multilingual-ai.png
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/kripa-sharma09/multilingual-ai-voice-assistant.git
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

1. The user records a voice message through the Gradio interface.
2. The application processes the audio input using Google Gemini.
3. Gemini generates an intelligent response in the user's language.
4. Edge TTS converts the generated text into speech.
5. Gradio displays the conversation and plays the audio response.

## Deployment

The application is deployed on **Render**, allowing users to access it through a web browser without setting up the project locally.

**Live URL:** https://multilingual-ai-voice-assistant-o4ke.onrender.com/

## Learning Outcomes

Through this project, I gained practical experience in:

- Integrating Google Gemini API into a Python application
- Implementing voice-based interaction
- Working with multilingual speech processing
- Converting text responses into speech using Edge TTS
- Building interactive applications using Gradio
- Deploying Python applications on Render
- Managing API keys securely using environment variables

## Future Improvements

- Explore fully offline voice recognition
- Integrate locally hosted language models
- Implement offline text-to-speech
- Expand support for additional languages
- Improve multilingual conversation capabilities

## Author

**Kripa Sharma M**
