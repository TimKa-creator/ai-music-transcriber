# 🎵 AI Music Transcriber Bot

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![AI](https://img.shields.io/badge/AI-Basic_Pitch-green)
![Music](https://img.shields.io/badge/Music-MuseScore_4-orange)
![Telegram](https://img.shields.io/badge/Interface-Aiogram-blue)

A Telegram bot that converts **voice messages (humming/singing)** into professional **sheet music (PNG)** and **MIDI files**.

The bot uses a sophisticated AI pipeline to separate vocals from background noise, transcribe audio to notes, apply music theory algorithms for cleanup, and render the final score.

---

## 🚀 Features

* **🎙️ Vocal Isolation:** Uses **Demucs (Hybrid Transformer)** to separate vocals from accompaniment or background noise.
* **🎼 AI Transcription:** Utilizes Spotify's **Basic Pitch** neural network for lightweight and accurate audio-to-MIDI conversion.
* **🧠 Intelligent Post-Processing:**
    * **Monophonic Filter:** Converts polyphonic detection errors into a clean, single-voice melody.
    * **Range Filter:** Automatically removes artifacts (low-end rumble or high-frequency noise) outside the human vocal range.
    * **Rhythm Quantization:** Snaps notes to a readable rhythmic grid (eighths/quarters).
    * **Legato Gap Filling:** Smooths out the melody by filling micro-gaps between notes.
* **🎨 Pro Rendering:** Uses **MuseScore 4** via command-line automation (JSON jobs) to generate high-quality sheet music images.

---

## 🛠️ Tech Stack & Architecture

The processing pipeline consists of 4 stages:

1.  **Input:** User sends a voice message via Telegram (`aiogram`).
2.  **Cleaning:** `Demucs` isolates the vocal stem.
3.  **Transcription:** `Basic Pitch` converts audio to a raw MIDI file.
4.  **Logic & Theory (`music21`):**
    * The raw MIDI is analyzed.
    * Chords are reduced to single notes (top melody).
    * Key signature is detected automatically.
    * Time signature is standardized to 4/4.
5.  **Output:** The clean MIDI is sent to MuseScore 4 to render a `.png` file, which is returned to the user.

---

## ⚙️ Installation

### Prerequisites
* **Python 3.10+**
* **MuseScore 4** (Installed in default path or configured in script).
* **FFmpeg** (Added to system PATH).

### Steps

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/TimKa-creator/ai-music-transcriber.git](https://github.com/TimKa-creator/ai-music-transcriber.git)
    cd ai-music-transcriber
    ```

2.  **Create a virtual environment**
    ```bash
    python -m venv .venv
    # Windows
    .\.venv\Scripts\activate
    # Linux/Mac
    source .venv/bin/activate
    ```

3.  **Install PyTorch (CPU Version recommended for stability)**
    ```bash
    pip install "torch==2.5.1" "torchaudio==2.5.1" "torchvision==0.20.1" --index-url [https://download.pytorch.org/whl/cpu](https://download.pytorch.org/whl/cpu)
    ```

4.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Configuration**
    Create a `.env` file in the root directory:
    ```env
    BOT_TOKEN=your_telegram_bot_token_here
    ```
    *Note: Verify `MUSESCORE_EXE_PATH` in `my_converter.py` matches your local installation.*

6.  **Run the bot**
    ```bash
    python main.py
    ```

---

## 📂 Project Structure

* `main.py` - Bot entry point, handles Telegram updates and file downloads.
* `my_converter.py` - Core logic: Demucs wrapper, MIDI conversion, Music21 processing, and MuseScore rendering.
* `requirements.txt` - Python dependencies.

---

## 🐛 Troubleshooting

* **WinError 1114 (DLL failed):** This is common with PyTorch on Windows. Ensure you have installed the **Microsoft Visual C++ Redistributable** package.
* **MuseScore not generating images:** The bot uses the `--job` JSON argument for MuseScore 4. Ensure MuseScore 4 is installed and the path in `my_converter.py` is correct.
* **FFmpeg not found:** Demucs requires FFmpeg. Install it via `winget install Gyan.FFmpeg` and restart your terminal.

---

## 📜 License

This project is open-source. Feel free to use it for educational purposes.