# import os
# import sys
# import dotenv
# import pyaudio
# import wave
# import json

# # ---------------------------------------------------------
# # LOAD ENVIRONMENT VARIABLES
# # ---------------------------------------------------------
# dotenv.load_dotenv()
# API_TOKEN = os.getenv("HF_API_TOKEN")

# if not API_TOKEN:
#     raise ValueError("HF_API_TOKEN not found. Add it to your .env file.")

# # ---------------------------------------------------------
# # CHECK MICROPHONE ACCESS
# # ---------------------------------------------------------
# def check_microphone():
#     """Check if microphone is available and accessible"""
#     print("\n🔍 Checking microphone access...")
    
#     p = pyaudio.PyAudio()
    
#     # List all audio devices
#     device_count = p.get_device_count()
#     print(f"\n📱 Found {device_count} audio device(s):")
    
#     input_devices = []
#     for i in range(device_count):
#         info = p.get_device_info_by_index(i)
#         if info['maxInputChannels'] > 0:
#             input_devices.append(i)
#             print(f"   [{i}] {info['name']} (Input channels: {info['maxInputChannels']})")
    
#     if not input_devices:
#         print("\n❌ No input devices found!")
#         p.terminate()
#         return None
    
#     # Get default input device
#     try:
#         default_device = p.get_default_input_device_info()
#         default_index = default_device['index']
#         print(f"\n✅ Default input device: [{default_index}] {default_device['name']}")
        
#         # Test if we can open it
#         try:
#             test_stream = p.open(
#                 format=pyaudio.paInt16,
#                 channels=1,
#                 rate=16000,
#                 input=True,
#                 input_device_index=default_index,
#                 frames_per_buffer=1024
#             )
#             test_stream.close()
#             print("✅ Microphone is accessible!")
#             p.terminate()
#             return default_index
#         except Exception as e:
#             print(f"❌ Cannot access microphone: {e}")
#             p.terminate()
#             return None
            
#     except OSError as e:
#         print(f"❌ No default input device found: {e}")
#         if input_devices:
#             print(f"💡 Try using device index: {input_devices[0]}")
#             p.terminate()
#             return input_devices[0]
#         p.terminate()
#         return None

# # ---------------------------------------------------------
# # RECORD AUDIO FROM MICROPHONE
# # ---------------------------------------------------------
# def record_audio(filename="input.wav", duration=3, device_index=None):
#     """Record audio with proper error handling"""
#     CHUNK = 1024
#     FORMAT = pyaudio.paInt16
#     CHANNELS = 1
#     RATE = 16000

#     p = pyaudio.PyAudio()
    
#     try:
#         print(f"\n🎙️ Recording {duration} seconds...")
#         print("   (Speak clearly into your microphone)")
        
#         stream = p.open(
#             format=FORMAT,
#             channels=CHANNELS,
#             rate=RATE,
#             input=True,
#             input_device_index=device_index,
#             frames_per_buffer=CHUNK
#         )

#         frames = []
#         for i in range(int(RATE / CHUNK * duration)):
#             try:
#                 data = stream.read(CHUNK, exception_on_overflow=False)
#                 frames.append(data)
#                 # Progress indicator
#                 if i % 10 == 0:
#                     print(".", end="", flush=True)
#             except Exception as e:
#                 print(f"\n⚠️ Buffer overflow: {e}")
#                 continue

#         print()  # New line after dots
#         stream.stop_stream()
#         stream.close()
        
#     except Exception as e:
#         print(f"\n❌ Recording failed: {e}")
#         p.terminate()
#         return None
#     finally:
#         p.terminate()

#     # Save to WAV file
#     try:
#         wf = wave.open(filename, 'wb')
#         wf.setnchannels(CHANNELS)
#         wf.setsampwidth(p.get_sample_size(FORMAT))
#         wf.setframerate(RATE)
#         wf.writeframes(b''.join(frames))
#         wf.close()
#         print(f"✔️ Recording saved to {filename}")
#         return filename
#     except Exception as e:
#         print(f"❌ Failed to save recording: {e}")
#         return None

# # ---------------------------------------------------------
# # USE HUGGINGFACE INFERENCE CLIENT (NEW API)
# # ---------------------------------------------------------
# def transcribe_audio(filename):
#     """Use the new HuggingFace Inference Client"""
#     try:
#         from huggingface_hub import InferenceClient
        
#         print("\n🗣️ Transcribing audio with Whisper...")
#         client = InferenceClient(token=API_TOKEN)
        
#         with open(filename, "rb") as f:
#             result = client.automatic_speech_recognition(f.read())
        
#         return result
        
#     except ImportError:
#         print("❌ huggingface_hub not installed!")
#         print("   Run: pip install huggingface-hub")
#         return None
#     except Exception as e:
#         print(f"❌ Transcription error: {e}")
#         return None

# def extract_phonemes(filename):
#     """Extract phonemes using HuggingFace model"""
#     try:
#         from huggingface_hub import InferenceClient
        
#         print("\n🔤 Extracting phonemes...")
#         client = InferenceClient(token=API_TOKEN)
        
#         with open(filename, "rb") as f:
#             audio_data = f.read()
        
#         # Try the phoneme model
#         result = client.post(
#             json={"inputs": audio_data},
#             model="facebook/wav2vec2-lv-60-espeak-cv-ft"
#         )
        
#         return result
        
#     except ImportError:
#         print("❌ huggingface_hub not installed!")
#         print("   Run: pip install huggingface-hub")
#         return None
#     except Exception as e:
#         print(f"❌ Phoneme extraction error: {e}")
#         return None

# # ---------------------------------------------------------
# # COMPARE PHONEMES
# # ---------------------------------------------------------
# def compare_phonemes(reference, user):
#     """Compare phoneme sequences"""
#     if not user or not reference:
#         print("⚠️ Cannot compare - missing phoneme data")
#         return []
    
#     mismatches = []
#     min_len = min(len(reference), len(user))

#     for i in range(min_len):
#         if reference[i] != user[i]:
#             mismatches.append({
#                 'position': i,
#                 'expected': reference[i],
#                 'actual': user[i]
#             })

#     if len(reference) != len(user):
#         mismatches.append({
#             'type': 'length_mismatch',
#             'expected_length': len(reference),
#             'actual_length': len(user)
#         })

#     return mismatches

# # ---------------------------------------------------------
# # MAIN PIPELINE
# # ---------------------------------------------------------
# if __name__ == "__main__":
#     print("=" * 60)
#     print("   MISPRONUNCIATION DETECTION SYSTEM")
#     print("=" * 60)

#     # STEP 0 — Check microphone
#     mic_index = check_microphone()
    
#     if mic_index is None:
#         print("\n❌ Cannot proceed without microphone access!")
#         print("\n💡 Troubleshooting:")
#         print("   1. Check if your microphone is connected")
#         print("   2. Check system permissions for microphone access")
#         print("   3. Try: sudo apt-get install portaudio19-dev")
#         sys.exit(1)
    
#     # Ask user to continue
#     input("\n✅ Microphone ready. Press ENTER to start recording...")

#     # STEP 1 — Record audio
#     audio_file = record_audio("user.wav", duration=4, device_index=mic_index)
    
#     if not audio_file:
#         print("❌ Recording failed!")
#         sys.exit(1)

#     # STEP 2 — Transcribe
#     transcription = transcribe_audio(audio_file)
    
#     if transcription:
#         text = transcription if isinstance(transcription, str) else transcription.get("text", "")
#         print(f"\n📝 You said: '{text}'")
#     else:
#         print("\n⚠️ Transcription failed, continuing anyway...")
#         text = ""

#     # STEP 3 — Extract phonemes
#     phoneme_result = extract_phonemes(audio_file)
    
#     if phoneme_result:
#         print(f"\n📊 Phoneme data received")
#         print(json.dumps(phoneme_result, indent=2)[:500])  # First 500 chars
        
#         # Parse phonemes based on result structure
#         if isinstance(phoneme_result, dict) and "text" in phoneme_result:
#             user_phonemes = phoneme_result["text"].split()
#         elif isinstance(phoneme_result, str):
#             user_phonemes = phoneme_result.split()
#         else:
#             user_phonemes = []
#     else:
#         user_phonemes = []

#     # STEP 4 — Compare (example)
#     reference_word = "hello"
#     reference_phonemes = ["h", "ə", "l", "oʊ"]
    
#     print(f"\n📉 Pronunciation Analysis for '{reference_word}':")
#     print(f"   Expected: {' '.join(reference_phonemes)}")
#     print(f"   Detected: {' '.join(user_phonemes) if user_phonemes else 'N/A'}")
    
#     if user_phonemes:
#         mismatches = compare_phonemes(reference_phonemes, user_phonemes)
        
#         if mismatches:
#             print("\n⚠️ PRONUNCIATION ERRORS:")
#             for m in mismatches:
#                 if 'position' in m:
#                     print(f"   Position {m['position']}: '{m['expected']}' → '{m['actual']}'")
#                 elif 'type' in m:
#                     print(f"   Length: expected {m['expected_length']}, got {m['actual_length']}")
#         else:
#             print("\n✅ Perfect pronunciation!")
    
#     print("\n" + "=" * 60)
#     print("   SESSION COMPLETE")
#     print("=" * 60)

import os
import sys
import dotenv
import pyaudio
import wave
import json
import requests

# ---------------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# ---------------------------------------------------------
dotenv.load_dotenv()
API_TOKEN = os.getenv("HF_API_TOKEN")

if not API_TOKEN:
    raise ValueError("HF_API_TOKEN not found. Add it to your .env file.")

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
                print(f"\n⚠️ Buffer overflow: {e}")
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
# USE HUGGINGFACE INFERENCE CLIENT (NEW API)
# ---------------------------------------------------------
def transcribe_audio(filename):
    """Use the new HuggingFace Inference Client"""
    try:
        from huggingface_hub import InferenceClient
        
        print("\n🗣️ Transcribing audio with Whisper...")
        client = InferenceClient(token=API_TOKEN)
        
        # Pass the file path directly, not the bytes
        result = client.automatic_speech_recognition(filename)
        
        return result
        
    except ImportError:
        print("❌ huggingface_hub not installed!")
        print("   Run: pip install huggingface-hub")
        return None
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        return None

def extract_phonemes(filename):
    """Extract phonemes using speech recognition model"""
    try:
        from huggingface_hub import InferenceClient
        
        print("\n🔤 Extracting phonemes...")
        client = InferenceClient(token=API_TOKEN)
        
        # Use audio classification or speech recognition
        # Since wav2vec2-phoneme models work via ASR pipeline
        result = client.audio_classification(
            filename,
            model="facebook/wav2vec2-lv-60-espeak-cv-ft"
        )
        
        return result
        
    except ImportError:
        print("❌ huggingface_hub not installed!")
        print("   Run: pip install huggingface-hub")
        return None
    except Exception as e:
        print(f"⚠️ Phoneme extraction error: {e}")
        print("   Trying alternative method...")
        
        # Fallback: use direct HTTP request
        try:
            import requests
            
            headers = {"Authorization": f"Bearer {API_TOKEN}"}
            API_URL = "https://api-inference.huggingface.co/models/facebook/wav2vec2-lv-60-espeak-cv-ft"
            
            with open(filename, "rb") as f:
                data = f.read()
            
            response = requests.post(API_URL, headers=headers, data=data)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"   API returned: {response.status_code}")
                print(f"   {response.text[:200]}")
                return None
                
        except Exception as e2:
            print(f"   Fallback also failed: {e2}")
            return None

# ---------------------------------------------------------
# COMPARE PHONEMES
# ---------------------------------------------------------
def compare_phonemes(reference, user):
    """Compare phoneme sequences"""
    if not user or not reference:
        print("⚠️ Cannot compare - missing phoneme data")
        return []
    
    mismatches = []
    min_len = min(len(reference), len(user))

    for i in range(min_len):
        if reference[i] != user[i]:
            mismatches.append({
                'position': i,
                'expected': reference[i],
                'actual': user[i]
            })

    if len(reference) != len(user):
        mismatches.append({
            'type': 'length_mismatch',
            'expected_length': len(reference),
            'actual_length': len(user)
        })

    return mismatches

# ---------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("   MISPRONUNCIATION DETECTION SYSTEM")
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
    
    # Ask user to continue
    input("\n✅ Microphone ready. Press ENTER to start recording...")

    # STEP 1 — Record audio
    audio_file = record_audio("user.wav", duration=4, device_index=mic_index)
    
    if not audio_file:
        print("❌ Recording failed!")
        sys.exit(1)

    # STEP 2 — Transcribe
    transcription = transcribe_audio(audio_file)
    
    if transcription:
        text = transcription if isinstance(transcription, str) else transcription.get("text", "")
        print(f"\n📝 You said: '{text}'")
    else:
        print("\n⚠️ Transcription failed, continuing anyway...")
        text = ""

    # STEP 3 — Extract phonemes
    phoneme_result = extract_phonemes(audio_file)
    
    if phoneme_result:
        print(f"\n📊 Phoneme data received")
        print(json.dumps(phoneme_result, indent=2)[:500])  # First 500 chars
        
        # Parse phonemes based on result structure
        if isinstance(phoneme_result, dict) and "text" in phoneme_result:
            user_phonemes = phoneme_result["text"].split()
        elif isinstance(phoneme_result, str):
            user_phonemes = phoneme_result.split()
        else:
            user_phonemes = []
    else:
        user_phonemes = []

    # STEP 4 — Compare (example)
    reference_word = "hello"
    reference_phonemes = ["h", "ə", "l", "oʊ"]
    
    print(f"\n📉 Pronunciation Analysis for '{reference_word}':")
    print(f"   Expected: {' '.join(reference_phonemes)}")
    print(f"   Detected: {' '.join(user_phonemes) if user_phonemes else 'N/A'}")
    
    if user_phonemes:
        mismatches = compare_phonemes(reference_phonemes, user_phonemes)
        
        if mismatches:
            print("\n⚠️ PRONUNCIATION ERRORS:")
            for m in mismatches:
                if 'position' in m:
                    print(f"   Position {m['position']}: '{m['expected']}' → '{m['actual']}'")
                elif 'type' in m:
                    print(f"   Length: expected {m['expected_length']}, got {m['actual_length']}")
        else:
            print("\n✅ Perfect pronunciation!")
    
    print("\n" + "=" * 60)
    print("   SESSION COMPLETE")
    print("=" * 60)