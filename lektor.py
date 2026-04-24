import asyncio
import edge_tts
from pydub import AudioSegment
import os
import re

# --- Konfiguracja ścieżek i parametrów głosu ---
INPUT_ASS = "moje_napisy.ass"
OUTPUT_MP3 = "lektor_final.mp3"

# Parametry TTS (Text-to-Speech)
VOICE_NAME = "pl-PL-MarekNeural"
SPEED_RATE = "+5%"
PITCH_LEVEL = "-12Hz"

def parse_ass_time(time_str):
    """Konwersja formatu czasu ASS (H:MM:SS.xx) na milisekundy."""
    h, m, s_ms = time_str.split(':')
    s, ms_part = s_ms.split('.')
    # Przeliczenie na ms: godziny, minuty, sekundy i setne sekundy
    total_ms = (int(h) * 3600 + int(m) * 60 + int(s)) * 1000 + int(ms_part) * 10
    return total_ms

async def process_voiceover():
    """Główny proces budowania ścieżki lektorskiej."""
    if not os.path.exists(INPUT_ASS):
        print(f"Błąd: Brak pliku {INPUT_ASS}")
        return

    print(f"Analiza pliku napisów: {INPUT_ASS}")
    
    dialogues = []
    total_duration = 0
    
    # 1. Parsowanie pliku ASS i czyszczenie tekstu
    with open(INPUT_ASS, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith("Dialogue:"):
                parts = line.split(',', 9)
                if len(parts) == 10:
                    start_ms = parse_ass_time(parts[1])
                    end_ms = parse_ass_time(parts[2])
                    text = parts[9].strip()
                    
                    # Usuwanie tagów formatowania ASS (np. {\i1}, \N)
                    text = text.replace("\\N", " ").replace("\\n", " ")
                    text = re.sub(r'\{.*?\}', '', text).strip()
                    
                    if text:
                        dialogues.append((start_ms, text))
                        total_duration = max(total_duration, end_ms)

    print(f"Przygotowanie ścieżki: {len(dialogues)} kwestii.")
    
    # 2. Inicjalizacja pustej ścieżki audio (cisza)
    full_audio = AudioSegment.silent(duration=total_duration + 2000)
    
    # 3. Synteza mowy i nakładanie na oś czasu
    for i, (start_ms, text) in enumerate(dialogues):
        temp_fn = f"temp_line_{i}.mp3"
        try:
            # Synteza TTS przez Microsoft Edge API
            comm = edge_tts.Communicate(text, VOICE_NAME, rate=SPEED_RATE, pitch=PITCH_LEVEL)
            await comm.save(temp_fn)
            
            # Wczytanie kwestii i miksowanie w odpowiednim punkcie czasowym
            line_audio = AudioSegment.from_mp3(temp_fn)
            full_audio = full_audio.overlay(line_audio, position=start_ms)
            
            os.remove(temp_fn) # Sprzątanie plików tymczasowych
        except Exception as e:
            print(f"Błąd w linii {i}: {text} -> {e}")
        
        if (i + 1) % 20 == 0:
            print(f"Postęp: {(i+1)/len(dialogues)*100:.1f}%")

    # 4. Eksport finalnego materiału
    print("Eksport do pliku wynikowego...")
    full_audio.export(OUTPUT_MP3, format="mp3")
    print(f"Sukces. Plik zapisany: {OUTPUT_MP3}")

if __name__ == "__main__":
    asyncio.run(process_voiceover())