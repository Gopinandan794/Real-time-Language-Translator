import os
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

import speech_recognition as sr
from googletrans import Translator, LANGUAGES as GT_LANGS
from gtts import gTTS
from gtts.lang import tts_langs

from pydub import AudioSegment
from pydub.playback import play


# ---------------- LANGUAGE SETUP ----------------
gt_code_to_name = {c: n.title() for c, n in GT_LANGS.items()}
gt_name_to_code = {n: c for c, n in gt_code_to_name.items()}

tts_supported = tts_langs()
tts_name_to_code = {v.title(): k for k, v in tts_supported.items()}

ALL_LANGS = sorted(gt_name_to_code.keys())
TTS_LANGUAGES = sorted(tts_name_to_code.keys())

recognizer = sr.Recognizer()
translator = Translator()

MIC_INDEX = 1   # ✅ Your working microphone index
listening = False  # state


# ---------------- AUDIO OUTPUT ----------------
def speak_text(text, lang):
    filename = "speak_rt.mp3"
    gTTS(text=text, lang=lang).save(filename)

    def play_audio():
        sound = AudioSegment.from_file(filename, format="mp3")
        play(sound)
        os.remove(filename)

    threading.Thread(target=play_audio, daemon=True).start()


# ---------------- CONTINUOUS LISTEN CALLBACK ----------------
def callback(recognizer, audio):
    if not listening:
        return

    src_lang_name = src_combo.get()
    dest_lang_name = dest_combo.get()

    src_code = gt_name_to_code[src_lang_name]
    dest_code = tts_name_to_code[dest_lang_name]

    try:
        text = recognizer.recognize_google(audio, language=src_code)
        input_box.insert(tk.END, f"You said ({src_lang_name}): {text}\n")

        translated = translator.translate(text, dest=dest_code).text
        output_box.insert(tk.END, f"→ {translated}\n\n")

        if speak_var.get():
            speak_text(translated, dest_code)

    except:
        pass


# ---------------- START / STOP LISTENING ----------------
def start_listening():
    global listening, stop_thread
    listening = True
    try:
        stop_thread = recognizer.listen_in_background(sr.Microphone(device_index=MIC_INDEX), callback)
        status.set("🎤 LIVE: Speak anytime...")
    except:
        status.set("❌ Microphone error")


def stop_listening():
    global listening
    listening = False
    status.set("⛔ Stopped Listening")


# ---------------- TEXT TRANSLATION ----------------
def translate_text():
    text = text_input.get("1.0", tk.END).strip()
    if not text:
        return

    src_lang = src_combo.get()
    dest_lang = dest_combo.get()

    src_code = gt_name_to_code[src_lang]
    dest_code = tts_name_to_code[dest_lang]

    translated = translator.translate(text, src=src_code, dest=dest_code).text

    input_box.insert(tk.END, f"[{src_code}] {text}\n")
    output_box.insert(tk.END, f"→ {translated}\n\n")

    if speak_var.get():
        speak_text(translated, dest_code)


def clear_all():
    input_box.delete("1.0", tk.END)
    output_box.delete("1.0", tk.END)


# ---------------- GUI ----------------
root = tk.Tk()
root.title("🌍 Real-Time Voice Translator")
root.geometry("900x720")
root.configure(bg="#14161A")

tk.Label(root, text="Real-Time Language Translator",
         font=("Arial", 20, "bold"), fg="white", bg="#14161A").pack(pady=10)

frame_select = tk.Frame(root, bg="#14161A")
frame_select.pack(pady=5)

tk.Label(frame_select, text="Speak Language:", fg="white", bg="#14161A").grid(row=0, column=0)
src_combo = ttk.Combobox(frame_select, values=ALL_LANGS, width=30)
src_combo.set("English")
src_combo.grid(row=0, column=1)

tk.Label(frame_select, text="Translate To:", fg="white", bg="#14161A").grid(row=1, column=0)
dest_combo = ttk.Combobox(frame_select, values=TTS_LANGUAGES, width=30)
dest_combo.set("Kannada")
dest_combo.grid(row=1, column=1)

speak_var = tk.BooleanVar(value=True)
tk.Checkbutton(root, text="🔊 Speak Output", variable=speak_var,
               fg="white", bg="#14161A").pack()

status = tk.StringVar(value="Ready")
tk.Label(root, textvariable=status, fg="lightgreen", bg="#14161A", font=("Arial", 11)).pack()

tk.Button(root, text="▶️ Start Live Voice", command=start_listening,
          bg="#00C851", fg="white", width=20).pack(pady=4)

tk.Button(root, text="⛔ Stop Live Voice", command=stop_listening,
          bg="#ff4444", fg="white", width=20).pack(pady=4)

text_input = tk.Text(root, width=90, height=4)
text_input.pack()
tk.Button(root, text="🌐 Translate Text", command=translate_text,
          bg="#673AB7", fg="white").pack(pady=3)

tk.Button(root, text="🧹 Clear Output", command=clear_all,
          bg="#555", fg="white").pack(pady=4)

tk.Label(root, text="Input / Recognition:", fg="white", bg="#14161A").pack(anchor="w")
input_box = scrolledtext.ScrolledText(root, width=90, height=7)
input_box.pack()

tk.Label(root, text="Output:", fg="white", bg="#14161A").pack(anchor="w")
output_box = scrolledtext.ScrolledText(root, width=90, height=7)
output_box.pack()

root.mainloop()
