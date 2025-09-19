import tkinter as tk
import customtkinter as ctk
import google.generativeai as genai
import os
from threading import Thread

# --- Best Practice: Use environment variables for API keys ---
# It's highly recommended to store sensitive information like API keys
# outside of your source code.
# Before running the script, set an environment variable named 'GEMINI_API_KEY'.
# On Linux/macOS: export GEMINI_API_KEY="your_api_key_here"
# On Windows (in Command Prompt): set GEMINI_API_KEY="your_api_key_here"
# Note: You can also use a .env file and a library like `python-dotenv` for this.

# Configure Gemini API
try:
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
except KeyError:
    print("Error: GEMINI_API_KEY environment variable not set.")
    exit()

# Load the model outside the class to avoid reloading it on every call
# and to make it a shared resource.
MODEL = genai.GenerativeModel("gemini-2.5-flash")

class App(ctk.CTk):
    """
    Main application class for the Project Idea Generator.
    This structure separates the UI from the application logic.
    """
    def __init__(self):
        super().__init__()

        # --- UI Setup ---
        self.title("Gemini Project Idea Generator")
        self.geometry("750x600")
        ctk.set_appearance_mode("dark")  # Set appearance mode

        # Create main frame for better layout management
        main_frame = ctk.CTkFrame(self, corner_radius=10)
        main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        # --- Widgets ---
        self.create_widgets(main_frame)

    def create_widgets(self, parent_frame):
        """
        Organizes all UI widgets within the parent frame.
        """
        # Language Dropdown
        tk.Label(parent_frame, text="Select Language:", font=("Arial", 12)).pack(pady=(10, 5))
        languages = ["Python", "JavaScript", "Java", "C++", "Ruby", "Go", "Swift", "Kotlin", "PHP", "C#"]
        self.language_dropdown = ctk.CTkComboBox(parent_frame, values=languages)
        self.language_dropdown.set("Python")
        self.language_dropdown.pack(pady=5)

        # Difficulty Dropdown
        tk.Label(parent_frame, text="Select Difficulty:", font=("Arial", 12)).pack(pady=5)
        difficulties = ["Easy", "Medium", "Hard"]
        self.difficulty_dropdown = ctk.CTkComboBox(parent_frame, values=difficulties)
        self.difficulty_dropdown.set("Easy")
        self.difficulty_dropdown.pack(pady=5)

        # Checkboxes
        self.checkbox1 = ctk.CTkCheckBox(parent_frame, text="Include Database")
        self.checkbox1.pack(pady=10)
        
        self.checkbox2 = ctk.CTkCheckBox(parent_frame, text="Include API")
        self.checkbox2.pack(pady=10)

        # Generate Button
        self.generate_button = ctk.CTkButton(parent_frame, text="Generate Ideas", command=self.start_generation_thread)
        self.generate_button.pack(pady=20)

        # Result Textbox
        self.result = ctk.CTkTextbox(parent_frame, width=650, height=750, corner_radius=10)
        self.result.pack(pady=10, fill="x", expand=False)
        self.result.insert("0.0", "Click 'Generate Ideas' to get started...")
        self.result.configure(state="disabled") # Make it read-only

    def start_generation_thread(self):
        """
        Starts the generation process in a separate thread to prevent
        the GUI from freezing.
        """
        self.result.configure(state="normal")
        self.result.delete("0.0", "end")
        self.result.insert("0.0", "Generating ideas... Please wait.")
        self.result.configure(state="disabled")
        
        self.generate_button.configure(state="disabled", text="Generating...")
        
        # Create a new thread for the API call
        thread = Thread(target=self.generate_ideas)
        thread.start()

    def generate_ideas(self):
        """
        Handles the API call and updates the UI.
        This function runs in a separate thread.
        """
        prompt = "Please generate 10 ideas for coding projects."
        
        # Build the prompt based on user selections
        language = self.language_dropdown.get()
        difficulty = self.difficulty_dropdown.get()
        
        prompt += f" The programming language is {language}."
        prompt += f" The difficulty is {difficulty}."
        
        if self.checkbox1.get():
            prompt += " The project should include a database."
        if self.checkbox2.get():
            prompt += " The project should include an API."
        
        try:
            response = MODEL.generate_content(prompt)
            answer = response.text
            
            # Use `after()` to safely update the GUI from the thread
            self.after(0, self.update_result, answer, None)
            
        except Exception as e:
            error_message = f"Error: {str(e)}"
            self.after(0, self.update_result, None, error_message)

    def update_result(self, result_text, error_message):
        """
        Updates the UI with the final result or an error message.
        This function is called from the main thread using `after()`.
        """
        self.result.configure(state="normal")
        self.result.delete("0.0", "end")
        
        if result_text:
            self.result.insert("0.0", result_text)
        elif error_message:
            self.result.insert("0.0", error_message)
        
        self.result.configure(state="disabled")
        self.generate_button.configure(state="normal", text="Generate Ideas")

if __name__ == "__main__":
    app = App()
    app.mainloop()