import random
import string
import customtkinter as ctk
import tkinter as tk
from PIL import Image, ImageDraw, ImageFilter

# =====================================================================
# 1. BACKEND LOGIC FUNCTIONS (With Easy Mode Hints Enabled)
# =====================================================================

WORDLIST_FILENAME = "words.txt"
max_word_len = 6 

def load_words():
    global max_word_len
    print("Loading word list from file...")
    print("\n")
    try:
        inFile = open(WORDLIST_FILENAME, 'r')
        line = inFile.readline()
        wordlist = line.split()
        print("  ", len(wordlist), "words loaded.")
        
        if wordlist:
            max_word_len = max(len(w) for w in wordlist)
            print(f"  Maximum word length found in file: {max_word_len} letters.")
            
        return wordlist
    except FileNotFoundError:
        print(f"Error: {WORDLIST_FILENAME} nahi mili. Same folder mein rakhein.")
        return []

def choose_word(wordlist):
    return random.choice(wordlist)

wordlist = load_words()

def is_word_guessed(secret_word_param, letters_guessed_param):
    for letter in secret_word_param:
        if letter not in letters_guessed_param:
            return False
    return True

def get_guessed_word(secret_word_param, letters_guessed_param):
    guessed_so_far = []
    for letter in secret_word_param:
        if letter in letters_guessed_param:
            guessed_so_far.append(letter.upper())
        else:
            guessed_so_far.append("_")
    return " ".join(guessed_so_far)

def get_available_letters(letters_guessed_param):
    all_letters = list(string.ascii_lowercase)
    available = [l for l in all_letters if l not in letters_guessed_param]
    return "".join(available)


# =====================================================================
# 2. FRONTEND GRAPHICS & UI (Bigger Stand & Improved Proportions)
# =====================================================================

# Global UI States
root = None
secret_word = ""
letters_guessed = []
wrong_guesses = 0
body_parts = []

# UI Widgets References
word_label = None
canvas = None
keyboard_buttons = []
intro_frame = None
right_frame = None
restart_button = None

def create_blurred_bg(width, height):
    bg = Image.new("RGB", (width, height), "#141519")
    draw = ImageDraw.Draw(bg)
    draw.ellipse([250, 50, 550, 350], fill="#1a365d")
    draw.ellipse([400, 200, 700, 500], fill="#2e1a47")
    return bg.filter(ImageFilter.GaussianBlur(radius=80))

def force_refresh_dashes():
    global word_label, secret_word, letters_guessed
    if word_label:
        initial_dashes = get_guessed_word(secret_word, letters_guessed)
        word_label.configure(text=initial_dashes)

def start_game_from_intro():
    global intro_frame, root
    if intro_frame:
        intro_frame.place_forget()
    build_main_game_ui()
    
    if root:
        root.after(100, force_refresh_dashes)

def setup_easy_mode_hints():
    global secret_word, letters_guessed, keyboard_buttons
    
    vowels = ['a', 'e', 'i', 'o', 'u']
    hints_given = []
    
    for v in vowels:
        if v in secret_word:
            letters_guessed.append(v)
            hints_given.append(v.upper())
            
    if not hints_given and len(secret_word) > 2:
        letters_guessed.append(secret_word[0])
        letters_guessed.append(secret_word[-1])
        hints_given.append(secret_word[0].upper())
        hints_given.append(secret_word[-1].upper())

    if keyboard_buttons:
        for btn in keyboard_buttons:
            if btn.cget("text") in hints_given:
                btn.configure(state="disabled", fg_color="#3a4454")

def start_gui_game(word_to_guess):
    global root, secret_word, letters_guessed, wrong_guesses, body_parts, keyboard_buttons
    
    secret_word = word_to_guess.lower()
    letters_guessed = []
    wrong_guesses = 0
    body_parts = []
    keyboard_buttons = []
    
    setup_easy_mode_hints()
    
    root = ctk.CTk()
    root.geometry("800x500")
    root.title("Hangman Game - Easy Hint Mode")
    root.resizable(False, False)
    
    bg_pil = create_blurred_bg(800, 500)
    bg_image = ctk.CTkImage(light_image=bg_pil, dark_image=bg_pil, size=(800, 500))
    bg_label = ctk.CTkLabel(root, image=bg_image, text="")
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    
    setup_intro_screen()
    root.mainloop()

def setup_intro_screen():
    global intro_frame
    
    intro_frame = ctk.CTkFrame(root, width=800, height=500, fg_color="transparent", bg_color="transparent")
    intro_frame.place(x=0, y=0)
    
    title_label = ctk.CTkLabel(intro_frame, text="HANGMAN GAME", font=("Impact", 60), text_color="#1f6aa5", fg_color="transparent")
    title_label.place(relx=0.5, rely=0.32, anchor="center")
    
    instruction_label = ctk.CTkLabel(
        intro_frame, 
        text="OSSD ASSIGNMENT GAME\nMuhammad Usman Mustafa\nF2024408060\n[Easy Hint Mode Enabled]", 
        font=("Century Gothic", 16, "italic"), 
        text_color="#d3d3d3", 
        fg_color="transparent"
    )
    instruction_label.place(relx=0.5, rely=0.48, anchor="center")
    
    start_button = ctk.CTkButton(intro_frame, text="PLAY GAME", width=200, height=50, font=("Arial", 18, "bold"), fg_color="#1f6aa5", hover_color="#144d78", corner_radius=12, command=start_game_from_intro)
    start_button.place(relx=0.5, rely=0.65, anchor="center")

def build_main_game_ui():
    global canvas, word_label, right_frame, restart_button, secret_word, letters_guessed
    
    # Left Frame (Hangman Canvas Box)
    left_frame = ctk.CTkFrame(root, width=220, height=400, fg_color="#1e222b", border_color="#1f6aa5", border_width=1.5, corner_radius=15)
    left_frame.place(x=60, y=20)
    
    left_frame.pack_propagate(False)
    
   
    canvas = tk.Canvas(left_frame, width=216, height=396, bg="#1e222b", highlightthickness=0)
    canvas.place(relx=0.5, rely=0.5, anchor="center")
    
    draw_hangman_stand()
    
    # MAXIMUM SIZE WORD BOX
    word_border_frame = ctk.CTkFrame(root, width=340, height=70, fg_color="#1e222b", border_color="#1f6aa5", border_width=1.5, corner_radius=15)
    word_border_frame.place(x=560, y=55, anchor="center")
    
    font_size = 30 if max_word_len <= 10 else 24
    
    word_label = ctk.CTkLabel(word_border_frame, text="", font=("Consolas", font_size, "bold"), text_color="white")
    word_label.place(relx=0.5, rely=0.5, anchor="center")
    
    # Right Frame (Keyboard Panel)
    right_frame = ctk.CTkFrame(root, width=340, height=260, fg_color="#1e222b", border_color="#1f6aa5", border_width=1.5, corner_radius=15)
    right_frame.place(x=560, y=235, anchor="center")
    
    build_keyboard()
    
    # Restart Button
    restart_button = ctk.CTkButton(root, text="Restart", width=140, height=40, font=("Arial", 14, "bold"), fg_color="#1f6aa5", hover_color="#144d78", corner_radius=10, command=restart_game)
    restart_button.place(x=560, y=410, anchor="center")

def draw_hangman_stand():
   
    canvas.create_line(25, 360, 195, 360, width=8, fill="black")  
    canvas.create_line(55, 360, 55, 45, width=8, fill="black")    
    canvas.create_line(55, 45, 155, 45, width=7, fill="black")    
    canvas.create_line(155, 45, 155, 95, width=4, fill="black")   

def build_keyboard():
    global keyboard_buttons, letters_guessed
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for idx, l in enumerate(letters):
        row = idx // 6
        col = idx % 6
        
        x_pad = 20 + (col * 52)
        y_pad = 18 + (row * 48)
        
        btn = ctk.CTkButton(right_frame, text=l, width=42, height=38, corner_radius=10, font=("Arial", 13, "bold"), fg_color="#1f6aa5", hover_color="#144d78")
        btn.configure(command=lambda char=l, b=btn: letter_click(char, b))
        btn.place(x=x_pad, y=y_pad)
        
        if l.lower() in letters_guessed:
            btn.configure(state="disabled", fg_color="#3a4454")
            
        keyboard_buttons.append(btn)

def letter_click(letter, button_widget):
    global wrong_guesses, secret_word, letters_guessed
    
    letter_lower = letter.lower()
    letters_guessed.append(letter_lower)
    button_widget.configure(state="disabled", fg_color="#3a4454")
    
    current_display = get_guessed_word(secret_word, letters_guessed)
    word_label.configure(text=current_display)
    
    if letter_lower in secret_word:
        if is_word_guessed(secret_word, letters_guessed):
            word_label.configure(text="YOU WIN!", font=("Consolas", 26, "bold"), text_color="#2ecc71")
            disable_all_buttons()
    else:
        wrong_guesses += 1
        draw_next_body_part(wrong_guesses)
        
        if wrong_guesses == 6:
            word_label.configure(text=f"LOST! {secret_word.upper()}", font=("Consolas", 18, "bold"), text_color="#e74c3c")
            disable_all_buttons()
            root.after(300, animate_hanging)

def draw_next_body_part(step):
    global body_parts
   
    if step == 1:
        part = canvas.create_oval(130, 95, 180, 145, outline="red", width=3)       
    elif step == 2:
        part = canvas.create_line(155, 145, 155, 250, fill="red", width=3)       
    elif step == 3:
        part = canvas.create_line(155, 165, 115, 210, fill="red", width=3)       
    elif step == 4:
        part = canvas.create_line(155, 165, 195, 210, fill="red", width=3)       
    elif step == 5:
        part = canvas.create_line(155, 250, 115, 315, fill="red", width=3)       
    elif step == 6:
        part = canvas.create_line(155, 250, 195, 315, fill="red", width=3)      
    body_parts.append(part)

def animate_hanging(step=0):
    if wrong_guesses < 6 or step >= 10:
        return
    for part in body_parts:
        canvas.move(part, 0, 2)
    root.after(50, lambda: animate_hanging(step + 1))

def disable_all_buttons():
    for btn in keyboard_buttons:
        btn.configure(state="disabled")

def restart_game():
    global secret_word, letters_guessed, wrong_guesses, body_parts
    
    canvas.delete("all")
    draw_hangman_stand()
    body_parts = []
    wrong_guesses = 0
    letters_guessed = []
    
    secret_word = choose_word(wordlist).lower()
    setup_easy_mode_hints()
    
    font_size = 30 if max_word_len <= 10 else 24
    word_label.configure(text=get_guessed_word(secret_word, letters_guessed), font=("Consolas", font_size, "bold"), text_color="white")
    
    for btn in keyboard_buttons:
        if btn.cget("text").lower() in letters_guessed:
            btn.configure(state="disabled", fg_color="#3a4454")
        else:
            btn.configure(state="normal", fg_color="#1f6aa5")

# Main Execution Trigger
if __name__ == "__main__":
    if wordlist:
        random_secret_word = choose_word(wordlist).lower()
        start_gui_game(random_secret_word)