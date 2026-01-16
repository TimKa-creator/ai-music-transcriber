import logging
import subprocess
import shutil
import sys
import os
import json
from pathlib import Path

from basic_pitch.inference import predict_and_save
from basic_pitch import ICASSP_2022_MODEL_PATH

import music21
from music21 import stream, note, chord, clef, key, meter

MUSESCORE_EXE_PATH = r"C:\Program Files\MuseScore 4\bin\MuseScore4.exe"

logger = logging.getLogger(__name__)

if Path(MUSESCORE_EXE_PATH).exists():
    music21.environment.set('musicxmlPath', MUSESCORE_EXE_PATH)
    music21.environment.set('musescoreDirectPNGPath', MUSESCORE_EXE_PATH)

def extract_vocals(audio_path: Path) -> Path:
    try:
        logger.info(f"🔪 (1/4) Demucs...")
        output_folder = audio_path.parent / "separated"
        
        command = [
            sys.executable, "-m", "demucs", 
            "-n", "htdemucs", "--two-stems=vocals", 
            "-o", str(output_folder), str(audio_path)
        ]
        subprocess.run(command, check=True, capture_output=False)
        
        song_name = audio_path.stem
        vocals_path = output_folder / "htdemucs" / song_name / "vocals.wav"
        
        if vocals_path.exists():
            return vocals_path
    except Exception as e:
        logger.error(f"❌ Помилка Demucs: {e}")
    return audio_path

def audio_to_midi(audio_path_input: str | Path) -> Path:
    input_path = Path(audio_path_input)
    clean_audio = extract_vocals(input_path)
    output_directory = input_path.parent 
    
    logger.info(f"🚀 (2/4) AI...")

    expected_temp_midi = output_directory / f"{clean_audio.stem}_basic_pitch.mid"
    if expected_temp_midi.exists():
        try: expected_temp_midi.unlink()
        except: pass

    predict_and_save(
        audio_path_list=[str(clean_audio)],
        output_directory=str(output_directory),
        save_midi=True,
        sonify_midi=False,
        save_model_outputs=False,
        save_notes=False,
        model_or_model_path=ICASSP_2022_MODEL_PATH,
        onset_threshold=0.6,    
        frame_threshold=0.4,    
        minimum_note_length=80
    )
    
    final_midi = output_directory / f"{input_path.stem}_raw.mid"
    
    if expected_temp_midi.exists():
        shutil.move(str(expected_temp_midi), str(final_midi))
        shutil.rmtree(input_path.parent / "separated", ignore_errors=True)
        return final_midi
    else:
        fallback_path = clean_audio.parent / f"{clean_audio.stem}_basic_pitch.mid"
        if fallback_path.exists():
             shutil.move(str(fallback_path), str(final_midi))
             shutil.rmtree(input_path.parent / "separated", ignore_errors=True)
             return final_midi
        raise FileNotFoundError(f"AI файл не знайдено.")

def post_process_score(s: stream.Score) -> stream.Score:
    flat_stream = s.flatten()
    new_stream = stream.Part()
    
    for element in flat_stream.notesAndRests:
        if isinstance(element, chord.Chord):
            top_note = element.sortAscending()[-1]
            top_note.duration = element.duration
            new_stream.append(top_note)
        else:
            new_stream.append(element)

    try: new_stream.quantize([2], inPlace=True)
    except: pass

    key_sig = new_stream.analyze('key')
    final_score = stream.Score()
    part = stream.Part()
    part.append(clef.TrebleClef())
    part.append(key_sig)
    part.append(meter.TimeSignature('4/4'))
    
    for n in new_stream.notesAndRests:
        part.append(n)

    final_score.append(part)
    return final_score

def midi_to_image(midi_path: Path) -> Path:
    logger.info(f"🎨 (4/4) MuseScore: Генерація...")
    
    try:
        original_score = music21.converter.parse(midi_path)
        clean_score = post_process_score(original_score)
        
        temp_xml = midi_path.with_suffix('.musicxml')
        clean_score.write('musicxml', fp=temp_xml)
        
        clean_midi_path = midi_path.with_name(f"{midi_path.stem}_clean.mid")
        clean_score.write('midi', fp=clean_midi_path)

        output_png = midi_path.with_suffix('.png')
        job_file = midi_path.with_suffix('.json')
        
        job_data = [
            {
                "in": str(temp_xml.absolute()),
                "out": str(output_png.absolute())
            }
        ]
        
        with open(job_file, 'w') as f:
            json.dump(job_data, f)

        command = [MUSESCORE_EXE_PATH, '--job', str(job_file.absolute())]
        subprocess.run(command, check=True, timeout=90)
        
        possible_files = [
            output_png,
            midi_path.parent / f"{midi_path.stem}-1.png",
            midi_path.parent / f"{midi_path.stem}-01.png"
        ]
        
        final_image = None
        for p in possible_files:
            if p.exists():
                final_image = p
                if p != output_png:
                    try:
                        p.rename(output_png)
                        final_image = output_png
                    except:
                        pass
                break
        
        for f in [temp_xml, job_file]:
            if f.exists():
                try: f.unlink()
                except: pass

        if final_image:
            return final_image
        else:
            logger.error("MuseScore завершив роботу, але файл PNG не знайдено.")
            return None

    except Exception as e:
        logger.error(f"Помилка рендерингу: {e}")
        return None