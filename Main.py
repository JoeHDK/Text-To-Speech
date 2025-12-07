import os
from tkinter import Label, Entry, Button, Text, Scrollbar, Frame, Tk, filedialog
from tkinterdnd2 import DND_FILES, TkinterDnD
from gtts import gTTS
from PIL import Image, ImageTk
import pygame  # Import pygame for audio playback

# Initialize pygame mixer
pygame.mixer.init()

# Base folder and output directory setup
base_folder = r"C:\code\Text-To-Speech"
output_directory = os.path.join(base_folder, r"Output\Facts")

# Attempt to load icons with fallback
try:
    success_icon = ImageTk.PhotoImage(Image.open(os.path.join(base_folder, r"Icons\success.png")))
    failure_icon = ImageTk.PhotoImage(Image.open(os.path.join(base_folder, r"Icons\error.png")))
except Exception as e:
    success_icon = failure_icon = None
    print(f"Failed to load icons: {e}")


# Function to save audio using gTTS
def save_audio():
    text = text_input.get("1.0", "end-1c")
    base_filename = filename_entry.get()
    if not base_filename:
        base_filename = "output"
    filename = base_filename + ".mp3"
    file_path = os.path.join(directory, filename)

    # Check if file exists and handle renaming
    counter = 1
    while os.path.exists(file_path):
        filename = f"{base_filename}-{counter}.mp3"
        file_path = os.path.join(directory, filename)
        counter += 1

    try:
        tts = gTTS(text=text, lang='en', slow=False, tld='us')
        tts.save(file_path)
        feedback_label.config(image=success_icon, text="File saved successfully", compound='left')
    except Exception as e:
        feedback_label.config(image=failure_icon, text=f"Failed to save file: {str(e)}", compound='left')

# Function to check if preview is still playing
def check_preview_status():
    if pygame.mixer.music.get_busy():
        # Check again after 100ms
        root.after(100, check_preview_status)
    else:
        # Music finished, clear label
        pygame.mixer.music.unload()
        feedback_label.config(text="")

# Function to preview audio using pygame
def preview_audio():
    text = text_input.get("1.0", "end-1c")
    if not text.strip():
        feedback_label.config(image=failure_icon, text="No text to preview", compound='left')
        return

    try:
        # Stop and unload to release file lock (even if not currently playing)
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

        tts = gTTS(text=text, lang='en', slow=False, tld='us')
        # Save to a temporary file for preview
        preview_path = os.path.join(base_folder, "preview_temp.mp3")

        # Remove old preview file if it exists to avoid locking issues
        if os.path.exists(preview_path):
            try:
                os.remove(preview_path)
            except PermissionError:
                # If file is locked, ignore deletion (pygame might still have it open internally)
                pass

        tts.save(preview_path)

        # Load and play with pygame
        pygame.mixer.music.load(preview_path)
        pygame.mixer.music.play()

        feedback_label.config(image=success_icon, text="Playing preview...", compound='left')

        # Start checking status
        check_preview_status()

    except Exception as e:
        feedback_label.config(image=failure_icon, text=f"Preview failed: {str(e)}", compound='left')


# Function to update directory
def change_directory():
    global directory
    selected_directory = filedialog.askdirectory(initialdir=output_directory)
    if selected_directory:
        directory = selected_directory
        directory_label.config(text=f"Directory: {directory}")


# Function to load text from file
def load_text_from_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = file.read()
            text_input.delete('1.0', 'end')
            text_input.insert('1.0', data)
            filename_entry.delete(0, 'end')
            filename_entry.insert(0, os.path.splitext(os.path.basename(file_path))[0])
    except Exception as e:
        feedback_label.config(image=failure_icon, text=f"Failed to open file: {str(e)}", compound='left')


# Handle drop event
def drop(event):
    file_paths = root.tk.splitlist(event.data)
    if file_paths:
        load_text_from_file(file_paths[0])


# Setup GUI
root = TkinterDnD.Tk()
root.title("Text-to-Speech Converter")

# Set initial directory
directory = output_directory
directory_label = Label(root, text=f"Directory: {directory}")
directory_label.pack()

# Text input area
text_label = Label(root, text="Enter Text:")
text_label.pack()
text_frame = Frame(root)
text_frame.pack(fill="both", expand=True)
text_scrollbar = Scrollbar(text_frame)
text_scrollbar.pack(side="right", fill="y")
text_input = Text(text_frame, height=10, width=50, wrap="word", yscrollcommand=text_scrollbar.set)
text_input.pack(side="left", fill="both", expand=True)
text_input.drop_target_register(DND_FILES)
text_input.dnd_bind('<<Drop>>', drop)
text_scrollbar.config(command=text_input.yview)

# Filename entry
filename_label = Label(root, text="Enter filename (without extension):")
filename_label.pack()
filename_entry = Entry(root, width=50)
filename_entry.pack()

# Buttons
save_button = Button(root, text="Save Audio", command=save_audio)
save_button.pack()

preview_button = Button(root, text="Preview Audio", command=preview_audio)
preview_button.pack()

change_dir_button = Button(root, text="Change Directory", command=change_directory)
change_dir_button.pack()

# Feedback label
feedback_label = Label(root, text="", compound='left')
feedback_label.pack()

root.mainloop()