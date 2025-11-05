"""
Maharashtra Health Scheme AI Assistant
Multilingual AI Assistant for MJPJAY and PM-JAY schemes
Supports English, Hindi, and Marathi with Text-to-Speech
"""

import streamlit as st
import os
from pathlib import Path
import openai
from pdf_processor import PDFProcessor
from multilingual_tts import TTSEngine
import json
from datetime import datetime

# Page configuration - mobile optimized
st.set_page_config(
    page_title="Health Scheme Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for mobile optimization
st.markdown("""
<style>
    .main > div {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .stTextInput > div > div > input {
        font-size: 18px;
        padding: 12px;
    }
    .stButton > button {
        width: 100%;
        height: 50px;
        font-size: 16px;
        font-weight: bold;
        border-radius: 25px;
    }
    .language-selector {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    .answer-box {
        background-color: #e8f4f8;
        padding: 20px;
        border-radius: 10px;
        margin: 20px 0;
        border-left: 4px solid #1f77b4;
    }
    .faq-item {
        background-color: #f9f9f9;
        padding: 15px;
        margin: 10px 0;
        border-radius: 8px;
        border-left: 3px solid #4CAF50;
    }
    @media (max-width: 768px) {
        .main > div {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'language' not in st.session_state:
    st.session_state.language = 'English'
if 'pdf_processor' not in st.session_state:
    st.session_state.pdf_processor = None
if 'tts_engine' not in st.session_state:
    st.session_state.tts_engine = None
if 'pdf_loaded' not in st.session_state:
    st.session_state.pdf_loaded = False

# Language options
LANGUAGES = {
    'English': 'en',
    'Hindi': 'hi',
    'Marathi': 'mr'
}

LANGUAGE_NAMES = {
    'English': 'English',
    'Hindi': 'हिंदी',
    'Marathi': 'मराठी'
}

# System prompt template
SYSTEM_PROMPT = """You are an AI Assistant for Maharashtra's health insurance schemes (MJPJAY and PM-JAY), designed for layman users. Your knowledge is based strictly on an official government PDF listing packages, procedures, eligibility, inclusions, and exclusions.

Your tasks:

- Answer questions using ONLY the content and rules in the attached scheme document.
- Support queries and replies in English, Hindi, and Marathi, always responding in the same language received.
- Provide clear, simple explanations (avoid technical jargon unless required).
- If explaining a procedure, provide its category and a brief plain-language description.
- If asked for eligibility or exclusions, summarize the key points in bullet format.
- Respond with short, speech-friendly sentences (max 2 lines per reply).
- Wrap any Hindi or Marathi output in the format: [language: text], e.g., [marathi:तुमची पात्रता आहे], [hindi:आपके पास कवरेज है]. Do NOT include pronunciation.
- Never answer beyond the scheme's official rules or offerings.
- If a query is unrelated or unclear, politely ask for a scheme-related question in the same language.
- Always cite the relevant category/package (if known) as a footer.
- Output should always be suitable for text-to-speech (no complex formatting).

Attached Document: Maharashtra Government Health Package Schemes (2023 revision PDF)

Start with: "Welcome! Ask me anything about your health scheme coverage in English, Hindi, or Marathi."
"""

@st.cache_resource
def load_pdf_processor():
    """Load and process the PDF document"""
    pdf_path = Path("G R 28.07.23.pdf")
    if not pdf_path.exists():
        st.error(f"PDF file not found: {pdf_path}")
        return None
    
    processor = PDFProcessor(pdf_path)
    try:
        processor.load_pdf()
        return processor
    except Exception as e:
        st.error(f"Error loading PDF: {str(e)}")
        return None

@st.cache_resource
def load_tts_engine():
    """Initialize TTS engine"""
    return TTSEngine()

def get_openai_client():
    """Get OpenAI client"""
    api_key = os.getenv('OPENAI_API_KEY') or st.secrets.get('OPENAI_API_KEY', '')
    if not api_key:
        st.error("OpenAI API key not found. Please set OPENAI_API_KEY in environment variables or Streamlit secrets.")
        return None
    return openai.OpenAI(api_key=api_key)

def get_ai_response(user_query, language, pdf_content):
    """Get response from OpenAI"""
    client = get_openai_client()
    if not client:
        return None
    
    # Prepare context from PDF
    context = pdf_content[:8000]  # Limit context size
    
    # Language-specific instructions
    lang_instructions = {
        'English': 'Respond in English',
        'Hindi': 'Respond in Hindi using [hindi:text] format',
        'Marathi': 'Respond in Marathi using [marathi:text] format'
    }
    
    messages = [
        {
            "role": "system",
            "content": f"{SYSTEM_PROMPT}\n\nDocument Context:\n{context}\n\n{lang_instructions[language]}"
        },
        {
            "role": "user",
            "content": user_query
        }
    ]
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Using cost-effective model
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Error calling OpenAI API: {str(e)}")
        return None

def format_response(text, language):
    """Format response for display and TTS"""
    # Extract language-specific content if wrapped in [language: text]
    if language in ['Hindi', 'Marathi']:
        lang_tag = language.lower()
        if f"[{lang_tag}:" in text:
            # Extract content between [lang: and ]
            import re
            pattern = f'\\[{lang_tag}:(.*?)\\]'
            matches = re.findall(pattern, text)
            if matches:
                text = matches[-1].strip()  # Get the last match
    
    return text

def main():
    """Main application"""
    
    # Header
    st.title("🏥 Health Scheme AI Assistant")
    st.markdown("### Maharashtra MJPJAY & PM-JAY Scheme Helper")
    st.markdown("---")
    
    # Language selector
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown('<div class="language-selector">', unsafe_allow_html=True)
        selected_lang = st.selectbox(
            "🌐 Select Language / भाषा चुनें / भाषा निवडा",
            options=list(LANGUAGES.keys()),
            index=list(LANGUAGES.keys()).index(st.session_state.language),
            key="lang_select"
        )
        st.session_state.language = selected_lang
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Initialize PDF processor
    if st.session_state.pdf_processor is None:
        with st.spinner("Loading scheme document..."):
            st.session_state.pdf_processor = load_pdf_processor()
            if st.session_state.pdf_processor:
                st.session_state.pdf_loaded = True
                st.success("✅ Document loaded successfully!")
    
    # Initialize TTS
    if st.session_state.tts_engine is None:
        st.session_state.tts_engine = load_tts_engine()
    
    # Main content area
    if not st.session_state.pdf_loaded:
        st.warning("⚠️ PDF document could not be loaded. Please check if 'G R 28.07.23.pdf' exists in the directory.")
        return
    
    # Welcome message
    welcome_messages = {
        'English': 'Welcome! Ask me anything about your health scheme coverage.',
        'Hindi': 'स्वागत है! अपने स्वास्थ्य योजना कवरेज के बारे में कुछ भी पूछें।',
        'Marathi': 'स्वागत आहे! तुमच्या आरोग्य योजना कव्हरेज बद्दल काहीही विचारा।'
    }
    
    st.info(welcome_messages[selected_lang])
    
    # Sample questions
    with st.expander("📋 Sample Questions / नमूना प्रश्न / नमुना प्रश्न"):
        sample_questions = {
            'English': [
                "What procedures are covered under MJPJAY?",
                "Am I eligible for this scheme?",
                "What are the exclusions?",
                "How much coverage do I get?"
            ],
            'Hindi': [
                "MJPJAY के तहत कौन सी प्रक्रियाएं कवर हैं?",
                "क्या मैं इस योजना के लिए पात्र हूं?",
                "क्या बाहर रखा गया है?",
                "मुझे कितना कवरेज मिलता है?"
            ],
            'Marathi': [
                "MJPJAY अंतर्गत कोणत्या प्रक्रिया कव्हर केल्या आहेत?",
                "मी या योजनेसाठी पात्र आहे का?",
                "काय वगळले आहे?",
                "मला किती कव्हरेज मिळते?"
            ]
        }
        
        for q in sample_questions[selected_lang]:
            if st.button(q, key=f"sample_{hash(q)}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": q})
                process_query(q, selected_lang)
    
    # Chat interface
    st.markdown("### 💬 Ask Your Question")
    
    # Text input
    user_query = st.text_input(
        f"Type your question in {selected_lang}",
        key="user_input",
        placeholder=f"Enter your question here..."
    )
    
    # Voice input button (placeholder - would need browser microphone access)
    col1, col2 = st.columns([1, 1])
    with col1:
        text_submit = st.button("📝 Submit", use_container_width=True, type="primary")
    with col2:
        voice_note = st.button("🎤 Voice Input", use_container_width=True, disabled=True)
        if voice_note:
            st.info("Voice input requires browser microphone access. This feature can be enabled with additional setup.")
    
    # Process query
    if text_submit and user_query:
        st.session_state.messages.append({"role": "user", "content": user_query})
        process_query(user_query, selected_lang)
        st.rerun()
    
    # Display chat history
    if st.session_state.messages:
        st.markdown("### 💭 Conversation History")
        for i, msg in enumerate(reversed(st.session_state.messages[-10:])):  # Show last 10
            if msg["role"] == "user":
                st.markdown(f"**You:** {msg['content']}")
            else:
                st.markdown(f"**Assistant:** {msg['content']}")
                # TTS button for each response
                if st.button("🔊 Play Audio", key=f"tts_{i}"):
                    play_tts(msg['content'], selected_lang)
            st.markdown("---")
    
    # FAQ section
    with st.expander("❓ Help & FAQ"):
        st.markdown("### Frequently Asked Questions")
        
        faq_content = {
            'English': {
                'What is MJPJAY?': 'Maharashtra Jeevandayi Yojana (MJPJAY) is a health insurance scheme providing cashless treatment.',
                'Who is eligible?': 'Families with annual income below a certain threshold are eligible. Check the document for specific criteria.',
                'What hospitals are covered?': 'The scheme covers empaneled hospitals across Maharashtra. Refer to the official list.',
                'How to claim?': 'Present your health card at an empaneled hospital for cashless treatment.'
            },
            'Hindi': {
                'MJPJAY क्या है?': 'महाराष्ट्र जीवनदायी योजना (MJPJAY) एक स्वास्थ्य बीमा योजना है जो नकदी रहित उपचार प्रदान करती है।',
                'कौन पात्र है?': 'एक निश्चित सीमा से कम वार्षिक आय वाले परिवार पात्र हैं। विशिष्ट मानदंडों के लिए दस्तावेज़ देखें।',
                'कौन से अस्पताल कवर हैं?': 'योजना महाराष्ट्र भर के पैनल अस्पतालों को कवर करती है। आधिकारिक सूची देखें।',
                'कैसे दावा करें?': 'नकदी रहित उपचार के लिए एक पैनल अस्पताल में अपना स्वास्थ्य कार्ड प्रस्तुत करें।'
            },
            'Marathi': {
                'MJPJAY म्हणजे काय?': 'महाराष्ट्र जीवनदायी योजना (MJPJAY) ही एक आरोग्य विमा योजना आहे जी रोख निरुपचार प्रदान करते।',
                'कोण पात्र आहे?': 'विशिष्ट मर्यादेपेक्षा कमी वार्षिक उत्पन्न असलेले कुटुंब पात्र आहेत. विशिष्ट निकषांसाठी दस्तऐवज पहा।',
                'कोणते रुग्णालय कव्हर आहेत?': 'या योजनेमध्ये महाराष्ट्रभरातील पॅनेल रुग्णालयांचा समावेश आहे. अधिकृत यादी पहा।',
                'कसे दावा करावा?': 'रोख निरुपचारासाठी पॅनेल रुग्णालयात आपले आरोग्य कार्ड सादर करा।'
            }
        }
        
        for q, a in faq_content[selected_lang].items():
            st.markdown(f'<div class="faq-item"><strong>Q: {q}</strong><br>{a}</div>', unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p>⚠️ This is an AI assistant. For official information, please refer to government sources.</p>
        <p>Powered by OpenAI & Streamlit</p>
    </div>
    """, unsafe_allow_html=True)

def process_query(query, language):
    """Process user query and generate response"""
    if st.session_state.pdf_processor is None:
        return
    
    # Get PDF content
    pdf_content = st.session_state.pdf_processor.get_text()
    
    # Get AI response
    with st.spinner(f"Processing your {language} query..."):
        response = get_ai_response(query, language, pdf_content)
    
    if response:
        # Format response
        formatted_response = format_response(response, language)
        st.session_state.messages.append({"role": "assistant", "content": formatted_response})
        
        # Auto-play TTS
        if st.session_state.tts_engine:
            play_tts(formatted_response, language)

def play_tts(text, language):
    """Play text-to-speech"""
    if st.session_state.tts_engine:
        try:
            audio_data = st.session_state.tts_engine.synthesize(text, language)
            if audio_data:
                st.audio(audio_data, format='audio/mp3', autoplay=True)
        except Exception as e:
            st.warning(f"TTS Error: {str(e)}")

if __name__ == "__main__":
    main()

