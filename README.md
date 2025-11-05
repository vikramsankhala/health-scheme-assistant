# Health Scheme AI Assistant

A multilingual AI Assistant for Maharashtra's health insurance schemes (MJPJAY and PM-JAY) built with Streamlit and OpenAI.

## Features

- 🌐 **Multilingual Support**: English, Hindi, and Marathi
- 🔊 **Text-to-Speech**: Audio output in all supported languages
- 📱 **Mobile Optimized**: Responsive design for mobile devices
- 🤖 **AI-Powered**: Uses OpenAI GPT-4o-mini for intelligent responses
- 📄 **Document-Based**: Answers strictly from the official scheme PDF

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set OpenAI API Key

Create a `.streamlit/secrets.toml` file (for local development) or set in Streamlit Cloud:

```toml
OPENAI_API_KEY = "your-api-key-here"
```

Or set as environment variable:

```bash
export OPENAI_API_KEY="your-api-key-here"
```

### 3. Place PDF Document

Ensure `G R 28.07.23.pdf` is in the project root directory.

### 4. Run the Application

```bash
streamlit run streamlit_app.py
```

## Deployment on Streamlit Community Cloud

1. Push your code to GitHub
2. Go to [Streamlit Cloud](https://streamlit.io/cloud)
3. Connect your repository
4. Add `OPENAI_API_KEY` in the secrets section
5. Deploy!

## Usage

1. Select your preferred language (English/Hindi/Marathi)
2. Type or speak your question about the health scheme
3. Get AI-powered answers based on the official document
4. Listen to responses with text-to-speech

## Sample Questions

**English:**
- What procedures are covered under MJPJAY?
- Am I eligible for this scheme?
- What are the exclusions?

**Hindi:**
- MJPJAY के तहत कौन सी प्रक्रियाएं कवर हैं?
- क्या मैं इस योजना के लिए पात्र हूं?

**Marathi:**
- MJPJAY अंतर्गत कोणत्या प्रक्रिया कव्हर केल्या आहेत?
- मी या योजनेसाठी पात्र आहे का?

## File Structure

```
├── streamlit_app.py          # Main application
├── pdf_processor.py          # PDF text extraction
├── multilingual_tts.py       # Text-to-speech engine
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── G R 28.07.23.pdf         # Scheme document (place here)
```

## Notes

- The app requires internet connection for OpenAI API and gTTS
- Voice input feature requires additional browser microphone setup
- For production, consider adding rate limiting and caching

## License

This project is for educational/demonstration purposes.

