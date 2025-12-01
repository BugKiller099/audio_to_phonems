import os
import sys
import dotenv
import pyaudio
import wave
import json

# ---------------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# ---------------------------------------------------------
dotenv.load_dotenv()
API_TOKEN = os.getenv("HF_API_TOKEN")

if not API_TOKEN:
    raise ValueError("HF_API_TOKEN not found. Add it to your .env file.")

# ---------------------------------------------------------
# PHONEME DICTIONARY (ARPAbet format)
# ---------------------------------------------------------
PHONEME_DICT = {
    "hello": ["HH", "AH", "L", "OW"],
    "world": ["W", "ER", "L", "D"],
    "apple": ["AE", "P", "AH", "L"],
    "banana": ["B", "AH", "N", "AE", "N", "AH"],
    "computer": ["K", "AH", "M", "P", "Y", "UW", "T", "ER"],
    "python": ["P", "AY", "TH", "AA", "N"],
    "thank": ["TH", "AE", "NG", "K"],
    "you": ["Y", "UW"],
    "good": ["G", "UH", "D"],
    "morning": ["M", "AO", "R", "N", "IH", "NG"],
    "afternoon": ["AE", "F", "T", "ER", "N", "UW", "N"],
    "evening": ["IY", "V", "N", "IH", "NG"],
    "night": ["N", "AY", "T"],
    "please": ["P", "L", "IY", "Z"],
    "sorry": ["S", "AA", "R", "IY"],
    "yes": ["Y", "EH", "S"],
    "no": ["N", "OW"],
}

# ---------------------------------------------------------
# CHECK MICROPHONE ACCESS
# ---------------------------------------------------------
def check_microphone():
    """Check if microphone is available and accessible"""
    print("\n🔍 Checking microphone access...")
    
    p = pyaudio.PyAudio()
    
    # List all audio devices
    device_count = p.get_device_count()
    print(f"\n📱 Found {device_count} audio device(s):")
    
    input_devices = []
    for i in range(device_count):
        info = p.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:
            input_devices.append(i)
            print(f"   [{i}] {info['name']} (Input channels: {info['maxInputChannels']})")
    
    if not input_devices:
        print("\n❌ No input devices found!")
        p.terminate()
        return None
    
    # Get default input device
    try:
        default_device = p.get_default_input_device_info()
        default_index = default_device['index']
        print(f"\n✅ Default input device: [{default_index}] {default_device['name']}")
        
        # Test if we can open it
        try:
            test_stream = p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=default_index,
                frames_per_buffer=1024
            )
            test_stream.close()
            print("✅ Microphone is accessible!")
            p.terminate()
            return default_index
        except Exception as e:
            print(f"❌ Cannot access microphone: {e}")
            p.terminate()
            return None
            
    except OSError as e:
        print(f"❌ No default input device found: {e}")
        if input_devices:
            print(f"💡 Try using device index: {input_devices[0]}")
            p.terminate()
            return input_devices[0]
        p.terminate()
        return None

# ---------------------------------------------------------
# RECORD AUDIO FROM MICROPHONE
# ---------------------------------------------------------
def record_audio(filename="input.wav", duration=3, device_index=None):
    """Record audio with proper error handling"""
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000

    p = pyaudio.PyAudio()
    
    try:
        print(f"\n🎙️ Recording {duration} seconds...")
        print("   (Speak clearly into your microphone)")
        
        stream = p.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            input_device_index=device_index,
            frames_per_buffer=CHUNK
        )

        frames = []
        for i in range(int(RATE / CHUNK * duration)):
            try:
                data = stream.read(CHUNK, exception_on_overflow=False)
                frames.append(data)
                # Progress indicator
                if i % 10 == 0:
                    print(".", end="", flush=True)
            except Exception as e:
                continue

        print()  # New line after dots
        stream.stop_stream()
        stream.close()
        
    except Exception as e:
        print(f"\n❌ Recording failed: {e}")
        p.terminate()
        return None
    finally:
        p.terminate()

    # Save to WAV file
    try:
        wf = wave.open(filename, 'wb')
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(frames))
        wf.close()
        print(f"✔️ Recording saved to {filename}")
        return filename
    except Exception as e:
        print(f"❌ Failed to save recording: {e}")
        return None

# ---------------------------------------------------------
# TRANSCRIBE AUDIO USING WHISPER
# ---------------------------------------------------------
def transcribe_audio(filename):
    """Transcribe audio using HuggingFace Whisper"""
    try:
        from huggingface_hub import InferenceClient
        
        print("\n🗣️ Transcribing audio with Whisper...")
        client = InferenceClient(token=API_TOKEN)
        
        # Pass filename directly
        result = client.automatic_speech_recognition(filename)
        
        return result
        
    except ImportError:
        print("❌ huggingface_hub not installed!")
        print("   Run: pip install huggingface-hub")
        return None
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        return None

# ---------------------------------------------------------
# GET PHONEMES FROM TEXT USING DICTIONARY OR CMU DICT
# ---------------------------------------------------------
def text_to_phonemes(text):
    """Convert text to phonemes using dictionary or pronouncing library"""
    words = text.lower().strip().split()
    all_phonemes = []
    
    # Try using pronouncing library if available
    try:
        import pronouncing
        
        for word in words:
            phones = pronouncing.phones_for_word(word)
            if phones:
                # Take the first pronunciation
                phoneme_list = phones[0].split()
                all_phonemes.extend(phoneme_list)
            else:
                # Fallback to our dictionary
                if word in PHONEME_DICT:
                    all_phonemes.extend(PHONEME_DICT[word])
                else:
                    print(f"   ⚠️ Unknown word: '{word}'")
                    all_phonemes.append(f"[{word.upper()}]")
        
        return all_phonemes
        
    except ImportError:
        # Use our simple dictionary
        print("   💡 Using built-in phoneme dictionary")
        print("   💡 Install 'pronouncing' for better coverage: pip install pronouncing")
        
        for word in words:
            if word in PHONEME_DICT:
                all_phonemes.extend(PHONEME_DICT[word])
            else:
                print(f"   ⚠️ Unknown word: '{word}' (add to PHONEME_DICT)")
                all_phonemes.append(f"[{word.upper()}]")
        
        return all_phonemes

# ---------------------------------------------------------
# COMPARE PHONEMES (LEVENSHTEIN DISTANCE)
# ---------------------------------------------------------
def levenshtein_distance(s1, s2):
    """Calculate edit distance between two sequences"""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]

def compare_phonemes(reference, detected):
    """Compare reference and detected phonemes"""
    if not detected or not reference:
        return None
    
    # Calculate similarity
    distance = levenshtein_distance(reference, detected)
    max_len = max(len(reference), len(detected))
    accuracy = ((max_len - distance) / max_len) * 100 if max_len > 0 else 0
    
    # Find specific errors
    errors = []
    min_len = min(len(reference), len(detected))
    
    for i in range(min_len):
        if reference[i] != detected[i]:
            errors.append({
                'position': i,
                'expected': reference[i],
                'detected': detected[i]
            })
    
    # Check for length mismatch
    if len(reference) != len(detected):
        if len(detected) < len(reference):
            errors.append({
                'type': 'missing_phonemes',
                'count': len(reference) - len(detected)
            })
        else:
            errors.append({
                'type': 'extra_phonemes',
                'count': len(detected) - len(reference)
            })
    
    return {
        'accuracy': accuracy,
        'distance': distance,
        'errors': errors
    }

# ---------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("   MISPRONUNCIATION DETECTION SYSTEM")
    print("   (Using Speech-to-Text + Phoneme Dictionary)")
    print("=" * 60)

    # STEP 0 — Check microphone
    mic_index = check_microphone()
    
    if mic_index is None:
        print("\n❌ Cannot proceed without microphone access!")
        print("\n💡 Troubleshooting:")
        print("   1. Check if your microphone is connected")
        print("   2. Check system permissions for microphone access")
        print("   3. Try: sudo apt-get install portaudio19-dev")
        sys.exit(1)
    
    # Get target word/phrase from user
    print("\n" + "=" * 60)
    target_phrase = input("📝 Enter the word/phrase to practice (or press ENTER for 'hello'): ").strip()
    
    if not target_phrase:
        target_phrase = "hello"
    
    print(f"\n🎯 Target phrase: '{target_phrase}'")
    
    # Get reference phonemes
    reference_phonemes = text_to_phonemes(target_phrase)
    print(f"📚 Reference phonemes: {' '.join(reference_phonemes)}")
    
    # Ask user to continue
    input("\n✅ Ready. Press ENTER to start recording...")

    # STEP 1 — Record audio
    audio_file = record_audio("user.wav", duration=3, device_index=mic_index)
    
    if not audio_file:
        print("❌ Recording failed!")
        sys.exit(1)

    # STEP 2 — Transcribe
    transcription = transcribe_audio(audio_file)
    
    if not transcription:
        print("\n❌ Transcription failed! Cannot continue.")
        sys.exit(1)
    
    # Extract text from result
    if isinstance(transcription, dict):
        detected_text = transcription.get("text", "")
    else:
        detected_text = str(transcription)
    
    detected_text = detected_text.strip()
    
    print(f"\n📝 You said: '{detected_text}'")
    
    # Check if they said the right thing
    if detected_text.lower() != target_phrase.lower():
        print(f"⚠️ You said '{detected_text}' but expected '{target_phrase}'")
        print("   Analyzing your pronunciation anyway...")
    
    # STEP 3 — Convert detected text to phonemes
    print("\n🔤 Converting to phonemes...")
    detected_phonemes = text_to_phonemes(detected_text)
    print(f"🎤 Your phonemes: {' '.join(detected_phonemes)}")
    
    # STEP 4 — Compare
    print(f"\n📉 Pronunciation Analysis:")
    print(f"   Expected: {' '.join(reference_phonemes)}")
    print(f"   Detected: {' '.join(detected_phonemes)}")
    
    result = compare_phonemes(reference_phonemes, detected_phonemes)
    
    if result:
        print(f"\n📊 Accuracy Score: {result['accuracy']:.1f}%")
        print(f"   Edit Distance: {result['distance']}")
        
        if result['errors']:
            print("\n⚠️ Pronunciation Issues Found:")
            for error in result['errors']:
                if 'position' in error:
                    print(f"   • Position {error['position']}: "
                          f"said '{error['detected']}' instead of '{error['expected']}'")
                elif error['type'] == 'missing_phonemes':
                    print(f"   • Missing {error['count']} phoneme(s)")
                elif error['type'] == 'extra_phonemes':
                    print(f"   • {error['count']} extra phoneme(s)")
        
        # Give feedback
        print("\n💬 Feedback:")
        if result['accuracy'] >= 95:
            print("   🌟 Excellent! Nearly perfect pronunciation!")
        elif result['accuracy'] >= 80:
            print("   ✅ Good job! Minor improvements needed.")
        elif result['accuracy'] >= 60:
            print("   📚 Keep practicing! You're making progress.")
        else:
            print("   💪 Try again! Focus on each sound carefully.")
    
    print("\n" + "=" * 60)
    print("   SESSION COMPLETE")
    print("=" * 60)
    
    # Ask if they want to try again
    again = input("\n🔄 Try again? (y/n): ").strip().lower()
    if again == 'y':
        os.system(f'python3 {__file__}')