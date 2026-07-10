import customtkinter as ctk
import keyboard
import threading
import time
import random

# Appearance and Theme settings for CustomTkinter
ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

# German QWERTZ-Layout for realistic typos (kept layout logic since you likely use a DE keyboard)
NEARBY_KEYS = {
    'q': 'wa', 'w': 'qeasd', 'e': 'wrsdf', 'r': 'etdfg', 't': 'ryfgh', 'z': 'tughj', 'u': 'zihjk', 'i': 'uojkl', 'o': 'ipkl', 'p': 'oüö',
    'a': 'qwsy', 's': 'awedxy', 'd': 'serfcx', 'f': 'drtgvc', 'g': 'ftyhbv', 'h': 'gzujnb', 'j': 'huikmn', 'k': 'jiolm', 'l': 'kopö',
    'y': 'asx', 'x': 'ysdc', 'c': 'xdfv', 'v': 'cfgb', 'b': 'vghn', 'n': 'bhjm', 'm': 'njk'
}

class HumanAutoTyper:
    def __init__(self, root):
        self.root = root
        self.root.title("Human Auto-Typer Pro")
        self.root.geometry("600x720")
        self.root.resizable(False, False)
        
        self.typing_active = False
        self.text_to_type = ""
        self.total_duration = 0
        self.human_factor = 0.5 
        
        # --- UI ELEMENTS ---
        
        # 1. Text Area
        self.text_label = ctk.CTkLabel(root, text="Text to type automatically:", font=ctk.CTkFont(weight="bold"))
        self.text_label.pack(pady=(20, 5), padx=20, anchor="w")
        
        self.text_area = ctk.CTkTextbox(root, height=180, width=560, font=ctk.CTkFont(size=13))
        self.text_area.pack(pady=(0, 15), padx=20)
        
        # 2. Settings Frame
        self.settings_frame = ctk.CTkFrame(root)
        self.settings_frame.pack(pady=10, padx=20, fill="x")
        
        self.mode_var = ctk.StringVar(value="cpm")
        
        self.rb_cpm = ctk.CTkRadioButton(self.settings_frame, text="Speed (Characters per Min - CPM)", 
                                         variable=self.mode_var, value="cpm")
        self.rb_cpm.grid(row=0, column=0, pady=(15, 10), padx=20, sticky="w")
        
        self.rb_duration = ctk.CTkRadioButton(self.settings_frame, text="Total Duration (in seconds)", 
                                              variable=self.mode_var, value="duration")
        self.rb_duration.grid(row=1, column=0, pady=(0, 15), padx=20, sticky="w")
        
        self.value_entry = ctk.CTkEntry(self.settings_frame, width=120, font=ctk.CTkFont(size=13))
        self.value_entry.insert(0, "300")
        self.value_entry.grid(row=0, column=1, rowspan=2, padx=20)
        
        # 3. Humanizer Slider Frame
        self.slider_frame = ctk.CTkFrame(root)
        self.slider_frame.pack(pady=10, padx=20, fill="x")
        
        self.slider_label = ctk.CTkLabel(self.slider_frame, text="Humanity / Error Rate:", font=ctk.CTkFont(weight="bold"))
        self.slider_label.pack(pady=(15, 0), padx=20, anchor="w")
        
        self.slider_desc = ctk.CTkLabel(self.slider_frame, text="(0 = Perfect Robot  |  100 = Clumsy with pauses & typos)", 
                                        text_color="gray", font=ctk.CTkFont(size=11))
        self.slider_desc.pack(padx=20, anchor="w")
        
        self.human_slider = ctk.CTkSlider(self.slider_frame, from_=0, to=100, number_of_steps=100)
        self.human_slider.set(50)
        self.human_slider.pack(pady=(10, 20), padx=20, fill="x")
        
        # 4. Start Button & Status
        self.start_btn = ctk.CTkButton(root, text="START (5 Sec Countdown)", 
                                       command=self.initiate_start, 
                                       font=ctk.CTkFont(weight="bold", size=14), 
                                       height=45, fg_color="#2FA572", hover_color="#248259")
        self.start_btn.pack(pady=(25, 10), padx=20, fill="x")
        
        self.status_label = ctk.CTkLabel(root, text="Status: Ready.", 
                                         text_color="#2FA572", font=ctk.CTkFont(weight="bold", size=13))
        self.status_label.pack(pady=5)

    def initiate_start(self):
        # Read text from CTkTextbox
        self.text_to_type = self.text_area.get("1.0", "end-1c")
            
        if not self.text_to_type.strip():
            self.update_status("Status: Please enter some text first!", "#FF4A4A") # Red
            return
            
        try:
            val = float(self.value_entry.get())
        except ValueError:
            self.update_status("Status: Invalid number in settings!", "#FF4A4A")
            return
            
        char_count = len(self.text_to_type)
        self.total_duration = (char_count / val) * 60 if self.mode_var.get() == "cpm" else val
        
        # Convert slider value (0-100) to human factor (0.0 - 1.0)
        self.human_factor = self.human_slider.get() / 100.0
            
        self.typing_active = True
        self.start_btn.configure(state="disabled", text="RUNNING...")
        
        self.start_countdown(5)

    def start_countdown(self, count):
        if not self.typing_active:
            self.start_btn.configure(state="normal", text="START (5 Sec Countdown)")
            return

        if count > 0:
            self.update_status(f"Status: Starting in {count} seconds... (Click target now!)", "#FFA500") # Orange
            self.root.after(1000, self.start_countdown, count - 1)
        else:
            self.update_status("Status: Typing... (Hold Ctrl+E to abort)", "#3A7EBF") # Blue
            threading.Thread(target=self.type_text, daemon=True).start()

    def interruptible_sleep(self, duration):
        """Pauses execution while checking passively if Ctrl+E is held down."""
        start = time.time()
        while time.time() - start < duration:
            if keyboard.is_pressed('ctrl+e'):
                self.typing_active = False
            if not self.typing_active:
                return False 
            time.sleep(0.01)
        return True

    def type_text(self):
        text = self.text_to_type
        char_count = len(text)
        hf = self.human_factor 
        
        start_time = time.time()
        target_end_time = start_time + self.total_duration
        
        burst_length = random.randint(3, 8)
        chars_in_current_burst = 0
        burst_factor = 1.0
        
        mistake_prob = hf * 0.08  
        pause_prob = hf * 0.25    
        
        for i, char in enumerate(text):
            if not self.typing_active:
                break
                
            # --- Time Calculation ---
            remaining_chars = char_count - i
            current_time = time.time()
            remaining_time = max(0.1, target_end_time - current_time)
            avg_time = remaining_time / remaining_chars
            
            # --- 1. INTENTIONAL TYPOS ---
            char_lower = char.lower()
            if hf > 0 and char_lower in NEARBY_KEYS and random.random() < mistake_prob:
                
                max_wrong_chars = 1 + int(hf * 2.5) 
                num_wrong = random.randint(1, max_wrong_chars)
                
                wrong_chars_typed = 0
                for w in range(num_wrong):
                    if w == 0:
                        w_char = random.choice(NEARBY_KEYS[char_lower])
                        if char.isupper(): w_char = w_char.upper()
                    else:
                        w_char = random.choice("abcdefghijklmnopqrstuvwxyz")
                        
                    keyboard.write(w_char, exact=True)
                    wrong_chars_typed += 1
                    
                    if not self.interruptible_sleep(random.uniform(0.1, 0.25)): break
                
                if not self.typing_active: break
                
                # Reaction time before correcting
                reaction = random.uniform(0.15, 0.3) + (hf * 0.4)
                if not self.interruptible_sleep(reaction): break
                
                # Deleting mistakes
                for _ in range(wrong_chars_typed):
                    keyboard.send('backspace')
                    if not self.interruptible_sleep(random.uniform(0.05, 0.15)): break
                
                if not self.typing_active: break
                
                # Recalculate time to catch up
                current_time = time.time()
                remaining_time = max(0.1, target_end_time - current_time)
                avg_time = remaining_time / remaining_chars
                
            # --- 2. TYPING CORRECT CHAR ---
            keyboard.write(char, exact=True)
            
            # --- 3. DYNAMIC DELAY ---
            chars_in_current_burst += 1
            if chars_in_current_burst >= burst_length:
                min_burst = 1.0 - (hf * 0.6)
                max_burst = 1.0 + (hf * 0.8)
                burst_factor = random.uniform(min_burst, max_burst)
                burst_length = random.randint(3, max(4, int(10 - (hf*3))))
                chars_in_current_burst = 0
                
            if char in " .,!?:;\n":
                if hf > 0 and random.random() < pause_prob:
                    max_pause_len = 0.5 + (hf * 1.5)
                    delay = min(remaining_time * 0.4, random.uniform(0.5, max_pause_len))
                else:
                    punct_mult = 1.0 + (hf * 0.5) 
                    delay = avg_time * punct_mult * random.uniform(1.0 - (hf*0.2), 1.0 + (hf*0.2))
            else:
                delay = avg_time * burst_factor * random.uniform(1.0 - (hf*0.2), 1.0 + (hf*0.2))
                
            if not self.interruptible_sleep(delay):
                break
                
        # Post-typing cleanup
        self.typing_active = False
        self.root.after(0, lambda: self.start_btn.configure(state="normal", text="START (5 Sec Countdown)"))
        
        if keyboard.is_pressed('ctrl+e'):
            self.update_status("Status: ABORTED by Ctrl+E!", "#FF4A4A")
        else:
            self.update_status("Status: Finished! Ready for the next run.", "#2FA572")

    def update_status(self, text, color):
        self.root.after(0, lambda: self.status_label.configure(text=text, text_color=color))

if __name__ == "__main__":
    app = ctk.CTk()
    gui = HumanAutoTyper(app)
    app.mainloop()