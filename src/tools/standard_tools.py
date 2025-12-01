# src/tools/standard_tools.py
from typing import List, Dict, Any
import json
import logging
import os
import subprocess

from pdfminer.high_level import extract_text

# Vertex AI Speech-to-Text v2
from google.cloud import speech_v2 as speech
from google.api_core import client_options


# ============================================
# DIRECTORIES
# ============================================
SHORTLIST_DIR = "ats/shortlists"
os.makedirs(SHORTLIST_DIR, exist_ok=True)

MAX_VERTEX_PAYLOAD = 9_500_000   # 9.5MB safe limit
CHUNK_SECONDS = 55               # ~55s chunks for <10MB each


# ============================================
# 1. SAVE SHORTLIST
# ============================================
def save_shortlist(shortlist: List[Dict[str, Any]]) -> dict:
    try:
        if not isinstance(shortlist, list):
            return {"path": None, "saved_count": 0, "error": "shortlist must be a list"}

        filename = os.path.join(
            SHORTLIST_DIR,
            "shortlist_" + os.urandom(4).hex() + ".json"
        )

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(shortlist, f, indent=2)

        return {"path": filename, "saved_count": len(shortlist)}

    except Exception as e:
        logging.exception("Failed to save shortlist")
        return {"path": None, "saved_count": 0, "error": str(e)}


# ============================================
# 2. PDF → TEXT
# ============================================
def pdf_to_text(pdf_path: str) -> dict:
    if not os.path.exists(pdf_path):
        return {"text": None, "error": f"File not found: {pdf_path}"}

    try:
        text = extract_text(pdf_path)
        return {"text": text}

    except Exception as e:
        logging.exception("PDF extraction failed")
        return {"text": None, "error": f"PDF extraction failed: {e}"}


# ============================================
# 3. EXTRACT AUDIO FROM VIDEO
# ============================================
def extract_audio(video_path: str) -> dict:
    try:
        if not os.path.exists(video_path):
            return {"audio_path": None, "error": f"Video file not found: {video_path}"}

        base, _ = os.path.splitext(video_path)
        audio_path = base + ".wav"

        cmd = [
            "ffmpeg",
            "-y",
            "-i", video_path,
            "-vn",
            "-acodec", "pcm_s16le",
            "-ar", "16000",
            "-ac", "1",
            audio_path,
        ]

        subprocess.run(cmd, check=True, capture_output=True)
        return {"audio_path": audio_path}

    except Exception as e:
        logging.exception("Error extracting audio")
        return {"audio_path": None, "error": f"Error extracting audio: {e}"}


# ============================================
# SPLIT WAV INTO CHUNKS
# ============================================
def split_wav_into_chunks(audio_path: str) -> List[str]:
    base = audio_path.replace(".wav", "")
    output_pattern = base + "_chunk_%03d.wav"

    cmd = [
        "ffmpeg", "-y",
        "-i", audio_path,
        "-f", "segment",
        "-segment_time", str(CHUNK_SECONDS),
        "-c", "copy",
        output_pattern
    ]

    subprocess.run(cmd, check=True, capture_output=True)

    directory = os.path.dirname(audio_path)
    prefix = os.path.basename(base + "_chunk_")

    chunk_files = [
        os.path.join(directory, f)
        for f in os.listdir(directory)
        if prefix in f and f.endswith(".wav")
    ]

    chunk_files.sort()
    return chunk_files


# ============================================
# 4. TRANSCRIBE AUDIO (VERTEX STT V2)
# ============================================
def transcribe_audio(audio_path: str) -> dict:
    """
    Transcribe audio safely using Vertex AI Speech-to-Text v2.
    Automatically chunks audio to avoid 10MB limit.
    AUTO-DELETES chunk files after transcription.
    """
    if not os.path.exists(audio_path):
        return {"transcript": None, "error": f"Audio file not found: {audio_path}"}

    chunks_to_delete = []

    try:
        project = os.environ["GCP_PROJECT_ID"]
        location = os.environ["GCP_LOCATION"]      
        recognizer_id = os.environ["SPEECH_RECOGNIZER_ID"]

        recognizer_path = (
            f"projects/{project}/locations/{location}/recognizers/{recognizer_id}"
        )

        # Regional endpoint
        client_options_var = client_options.ClientOptions(
            api_endpoint=f"{location}-speech.googleapis.com"
        )

        client = speech.SpeechClient(client_options=client_options_var)

        # Check size
        file_size = os.path.getsize(audio_path)

        if file_size < MAX_VERTEX_PAYLOAD:
            chunks = [audio_path]
        else:
            chunks = split_wav_into_chunks(audio_path)
            chunks_to_delete = chunks.copy()   # Save for cleanup

        full_transcript = ""

        # TRANSCRIBE chunks
        for chunk_path in chunks:
            with open(chunk_path, "rb") as f:
                audio_bytes = f.read()

            request = {
                "recognizer": recognizer_path,
                "config": {
                    "auto_decoding_config": {},
                    "language_codes": ["en-US"],
                    "model": "latest_long",
                },
                "content": audio_bytes,
            }

            response = client.recognize(request=request)

            # SAFE extraction
            for result in response.results:
                if (
                    hasattr(result, "alternatives")
                    and result.alternatives
                    and hasattr(result.alternatives[0], "transcript")
                ):
                    full_transcript += (result.alternatives[0].transcript or "") + " "

        return {"transcript": full_transcript.strip() or "(empty transcription)"}

    except Exception as e:
        logging.exception("Error during Vertex transcription")
        return {
            "transcript": None,
            "error": f"Vertex transcription failed: {e}"
        }

    finally:
        # CLEANUP chunk files
        for f in chunks_to_delete:
            try:
                os.remove(f)
            except:
                pass
