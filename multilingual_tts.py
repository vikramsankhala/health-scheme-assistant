"""
Multilingual Text-to-Speech Engine
Supports English, Hindi, and Marathi
"""

import os
import io
import logging
from typing import Optional
import re

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    logging.warning("gTTS not available. TTS features will be limited.")

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TTSEngine:
    """Text-to-Speech engine for multiple languages"""
    
    # Language codes for TTS
    LANGUAGE_CODES = {
        'English': 'en',
        'Hindi': 'hi',
        'Marathi': 'mr'
    }
    
    def __init__(self):
        self.use_gtts = GTTS_AVAILABLE
        self.use_pyttsx3 = PYTTSX3_AVAILABLE and not GTTS_AVAILABLE
        
        if not (self.use_gtts or self.use_pyttsx3):
            logger.warning("No TTS engine available. Install gTTS or pyttsx3.")
        
        # Initialize pyttsx3 if needed
        if self.use_pyttsx3:
            try:
                self.pyttsx3_engine = pyttsx3.init()
            except Exception as e:
                logger.error(f"Failed to initialize pyttsx3: {str(e)}")
                self.use_pyttsx3 = False
    
    def _clean_text(self, text: str, language: str) -> str:
        """Clean text for TTS"""
        # Remove language tags like [hindi:text] or [marathi:text]
        if language in ['Hindi', 'Marathi']:
            lang_tag = language.lower()
            pattern = f'\\[{lang_tag}:(.*?)\\]'
            matches = re.findall(pattern, text)
            if matches:
                text = matches[-1].strip()
        
        # Remove markdown and special formatting
        text = re.sub(r'\*\*|__|#+|`+', '', text)  # Remove markdown
        text = re.sub(r'\[.*?\]', '', text)  # Remove brackets
        text = re.sub(r'\(.*?\)', '', text)  # Remove parentheses (optional)
        text = text.strip()
        
        return text
    
    def synthesize(self, text: str, language: str = 'English') -> Optional[bytes]:
        """
        Synthesize speech from text
        
        Args:
            text: Text to convert to speech
            language: Language name (English, Hindi, Marathi)
            
        Returns:
            Audio data as bytes (MP3 format) or None if failed
        """
        if not text or not text.strip():
            return None
        
        # Clean text
        cleaned_text = self._clean_text(text, language)
        if not cleaned_text:
            return None
        
        lang_code = self.LANGUAGE_CODES.get(language, 'en')
        
        try:
            if self.use_gtts:
                return self._synthesize_gtts(cleaned_text, lang_code)
            elif self.use_pyttsx3:
                return self._synthesize_pyttsx3(cleaned_text, lang_code)
            else:
                logger.warning("No TTS engine available")
                return None
        except Exception as e:
            logger.error(f"TTS synthesis error: {str(e)}")
            return None
    
    def _synthesize_gtts(self, text: str, lang_code: str) -> Optional[bytes]:
        """Synthesize using gTTS (Google Text-to-Speech)"""
        try:
            # Limit text length for API
            max_length = 500
            if len(text) > max_length:
                text = text[:max_length] + "..."
            
            tts = gTTS(text=text, lang=lang_code, slow=False)
            
            # Save to bytes buffer
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            
            return audio_buffer.read()
        except Exception as e:
            logger.error(f"gTTS error: {str(e)}")
            return None
    
    def _synthesize_pyttsx3(self, text: str, lang_code: str) -> Optional[bytes]:
        """Synthesize using pyttsx3 (offline, limited language support)"""
        try:
            # Note: pyttsx3 has limited language support
            # It's mainly for English, may not work well for Hindi/Marathi
            if lang_code != 'en':
                logger.warning(f"pyttsx3 may not support {lang_code} well")
            
            # Save to temporary file
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
                tmp_path = tmp_file.name
            
            self.pyttsx3_engine.save_to_file(text, tmp_path)
            self.pyttsx3_engine.runAndWait()
            
            # Read file and convert to bytes
            with open(tmp_path, 'rb') as f:
                audio_data = f.read()
            
            # Clean up
            os.unlink(tmp_path)
            
            return audio_data
        except Exception as e:
            logger.error(f"pyttsx3 error: {str(e)}")
            return None
    
    def get_supported_languages(self) -> list:
        """Get list of supported languages"""
        return list(self.LANGUAGE_CODES.keys())

