# Automated AI Voice-over Generator

### Project Overview
An advanced media processing pipeline designed to convert subtitle files (.ASS) into synchronized audio voice-over tracks. This tool automates the entire production flow: from time-code parsing and text sanitization to neural speech synthesis and audio layering.

### Engineering Pipeline
* **Temporal Mapping:** Converts ASS time-codes (H:MM:SS.xx) into high-precision millisecond integers for frame-accurate audio placement.
* **Neural Text-to-Speech (TTS):** Leverages `edge-tts` (Microsoft Neural Voices) for human-like narration. Includes custom parameters for pitch and rate adjustment to match professional broadcasting standards.
* **Dynamic Audio Layering:** Utilizes `pydub` to perform non-destructive audio overlays. The script initializes a base silent track and programmatically "mixes" synthesized speech segments based on original subtitle timestamps.
* **Data Sanitization:** Implements Regex-based cleaning to strip technical tags and formatting codes from the input stream before synthesis.

### Tech Stack
* **Language:** Python 3.10+ (Asynchronous)
* **Audio Engine:** Pydub (FFmpeg backend)
* **Speech Engine:** Microsoft Edge TTS API
* **Logic:** RegEx, NumPy-style data handling, Asyncio
