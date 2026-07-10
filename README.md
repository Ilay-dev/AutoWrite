# Realistic Auto Typer

> A Python GUI tool that automatically types text for you. It features a "Humanity" slider to simulate real human typing behavior, including dynamic typing speeds, natural pauses, and intentional typos that are automatically corrected.

## Features

* **Two Speed Modes:** Define typing speed by Characters per Minute (CPM) or Total Duration (Seconds).
* **Humanity Slider (0-100):** `0` runs like a perfect robot, while `100` simulates a clumsy human who makes mistakes and corrects them.
* **Countdown:** A 5-second delay gives you time to switch to your target application.

## Installation

Install the required dependencies using pip:

```bash
pip install customtkinter keyboard
```

Run the script:

```bash
python autoWrite.py
```
> **Note:** Because this script uses the `keyboard` library to simulate key presses, you might need to run it as Administrator or with sudo, depending on your operating system.

## Usage

1. Paste your text into the main text area.
2. Choose your speed setting (CPM or Total Duration) and enter a number.
3. Adjust the Humanity slider to set how realistic or flawed the typing should look.
4. Click **START**.
5. Quickly click into the window or document where you want the text to appear. The script will start typing after exactly 5 seconds.
