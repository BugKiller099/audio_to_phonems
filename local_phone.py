import os
import sys
import pyaudio
import wave
import subprocess

# ---------------------------------------------------------
# PHONEME DICTIONARY (ARPAbet format) - Expanded
# ---------------------------------------------------------
PHONEME_DICT = {
    # Common words
    "hello": ["HH", "AH", "L", "OW"],
    "world": ["W", "ER", "L", "D"],
    "this": ["DH", "IH", "S"],
    "is": ["IH", "Z"],
    "the": ["DH", "AH"],
    "a": ["AH"],
    "an": ["AE", "N"],
    "of": ["AH", "V"],
    "to": ["T", "UW"],
    "and": ["AE", "N", "D"],
    "in": ["IH", "N"],
    "for": ["F", "AO", "R"],
    "have": ["HH", "AE", "V"],
    "has": ["HH", "AE", "Z"],
    "had": ["HH", "AE", "D"],
    
    # Common verbs
    "called": ["K", "AO", "L", "D"],
    "name": ["N", "EY", "M"],
    "dog": ["D", "AO", "G"],
    "cat": ["K", "AE", "T"],
    
    # Example words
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
    
    # Names (example)
    "indian": ["IH", "N", "D", "IY", "AH", "N"],
    "civic": ["S", "IH", "V", "IH", "K"],
    "sense": ["S", "EH", "N", "S"],
    "labrador": ["L", "AE", "B", "R", "AH", "D", "AO", "R"],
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
    
    input_devices = []
    for i in range(device_count):
        info = p.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:
            input_devices.append(i)
    
    if not input_devices:
        print("\n❌ No input devices found!")
        p.terminate()
        return None
    
    # Get default input device
    try:
        default_device = p.get_default_input_device_info()
        default_index = default_device['index']
        print(f"✅ Default input: {default_device['name']}")
        
        # Test if we can open it
        test_stream = p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            input_device_index=default_index,
            frames_per_buffer=1024
        )
        test_stream.close()
        print("✅ Microphone accessible!")
        p.terminate()
        return default_index
        
    except OSError:
        if input_devices:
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
        print("   Speak NOW!")
        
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
                if i % 10 == 0:
                    print("●", end="", flush=True)
            except:
                continue

        print("\n✔️ Recording complete!")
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
        return filename
    except Exception as e:
        print(f"❌ Failed to save: {e}")
        return None

# ---------------------------------------------------------
# OFFLINE TRANSCRIPTION USING WHISPER CLI
# ---------------------------------------------------------
def transcribe_audio_offline(filename):
    """Use local Whisper installation for transcription"""
    print("\n🗣️ Transcribing audio (offline)...")
    
    try:
        # Try whisper command
        result = subprocess.run(
            ['whisper', filename, '--model', 'tiny', '--language', 'en', '--output_format', 'txt'],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        # Read the output file
        txt_file = filename.replace('.wav', '.txt')
        if os.path.exists(txt_file):
            with open(txt_file, 'r') as f:
                text = f.read().strip()
            os.remove(txt_file)  # Clean up
            return text
        else:
            print("⚠️ Whisper output not found")
            return None
            
    except FileNotFoundError:
        print("❌ Whisper not installed!")
        print("\n💡 Install with: pip install openai-whisper")
        print("   Or use API mode instead")
        return None
    except subprocess.TimeoutExpired:
        print("⏱️ Transcription timeout")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

# ---------------------------------------------------------
# GET PHONEMES FROM TEXT
# ---------------------------------------------------------
def text_to_phonemes(text):
    """Convert text to phonemes using dictionary"""
    # Remove punctuation and convert to lowercase
    import string
    text = text.translate(str.maketrans('', '', string.punctuation))
    words = text.lower().strip().split()
    
    all_phonemes = []
    
    # Try using pronouncing library if available
    try:
        import pronouncing
        
        for word in words:
            phones = pronouncing.phones_for_word(word)
            if phones:
                phoneme_list = phones[0].split()
                all_phonemes.extend(phoneme_list)
            elif word in PHONEME_DICT:
                all_phonemes.extend(PHONEME_DICT[word])
            else:
                # Skip unknown words with warning
                print(f"   ⚠️ '{word}' not in dictionary")
        
        return all_phonemes
        
    except ImportError:
        # Use built-in dictionary
        for word in words:
            if word in PHONEME_DICT:
                all_phonemes.extend(PHONEME_DICT[word])
            else:
                print(f"   ⚠️ '{word}' not in dictionary (install 'pronouncing' for more words)")
        
        return all_phonemes

# ---------------------------------------------------------
# COMPARE PHONEMES
# ---------------------------------------------------------
def compare_phonemes(reference, detected):
    """Compare reference and detected phonemes"""
    if not detected or not reference:
        return None
    
    # Simple accuracy calculation
    matches = sum(1 for i in range(min(len(reference), len(detected))) 
                  if i < len(reference) and i < len(detected) and reference[i] == detected[i])
    
    max_len = max(len(reference), len(detected))
    accuracy = (matches / max_len * 100) if max_len > 0 else 0
    
    # Find errors
    errors = []
    for i in range(min(len(reference), len(detected))):
        if reference[i] != detected[i]:
            errors.append({
                'position': i,
                'expected': reference[i],
                'detected': detected[i]
            })
    
    if len(reference) != len(detected):
        errors.append({
            'type': 'length',
            'expected': len(reference),
            'detected': len(detected)
        })
    
    return {
        'accuracy': accuracy,
        'errors': errors
    }

# ---------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------
if __name__ == "__main__":
    # Suppress ALSA warnings
    os.environ['ALSA_CARD'] = 'default'
    
    print("=" * 60)
    print("   PRONUNCIATION CHECKER (OFFLINE MODE)")
    print("=" * 60)

    # Check microphone
    mic_index = check_microphone()
    
    if mic_index is None:
        print("\n❌ No microphone found!")
        sys.exit(1)
    
    # Main loop
    while True:
        print("\n" + "=" * 60)
        target = input("📝 Word/phrase to practice (or 'quit'): ").strip()
        
        if target.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not target:
            target = "hello"
        
        print(f"\n🎯 Target: '{target}'")
        
        # Get reference phonemes
        reference = text_to_phonemes(target)
        
        if not reference:
            print("❌ No phonemes found. Try a different word.")
            continue
        
        print(f"📚 Reference: {' '.join(reference)}")
        input("\n✅ Press ENTER to record...")

        # Record
        audio_file = record_audio("user.wav", duration=3, device_index=mic_index)
        
        if not audio_file:
            continue

        # Transcribe
        result = transcribe_audio_offline(audio_file)
        
        if not result:
            print("\n⚠️ Transcription failed!")
            retry = input("Try again? (y/n): ")
            if retry.lower() != 'y':
                continue
            else:
                continue
        
        print(f"\n📝 You said: '{result}'")
        
        # Check if correct
        if result.lower().strip() != target.lower().strip():
            print(f"⚠️ Expected '{target}' but heard '{result}'")
        
        # Get detected phonemes
        detected = text_to_phonemes(result)
        print(f"🎤 Detected: {' '.join(detected)}")
        
        # Compare
        comparison = compare_phonemes(reference, detected)
        
        if comparison:
            print(f"\n📊 Accuracy: {comparison['accuracy']:.1f}%")
            
            if comparison['errors']:
                print("\n⚠️ Issues:")
                for e in comparison['errors']:
                    if 'position' in e:
                        print(f"   • Pos {e['position']}: '{e['detected']}' ≠ '{e['expected']}'")
                    elif e['type'] == 'length':
                        print(f"   • Length: expected {e['expected']}, got {e['detected']}")
            
            # Feedback
            if comparison['accuracy'] >= 95:
                print("\n🌟 Excellent!")
            elif comparison['accuracy'] >= 80:
                print("\n✅ Good job!")
            elif comparison['accuracy'] >= 60:
                print("\n📚 Keep practicing!")
            else:
                print("\n💪 Try again!")
        
        print("\n" + "-" * 60)