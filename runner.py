import os
import json
import random
import subprocess
import time
import glob
import keyboard

AZAHAR_PATH = r".\azahar.exe"
UNIVERSE_DIR = r".\universes"
STATE_FILE = r".\seed_state.json"
RESET_HOTKEY = "ctrl+r"

current_process = None

def load_previous_seed():
    """Reads the last loaded seed from the JSON file."""
    if not os.path.exists(STATE_FILE):
        return None
    try:
        with open(STATE_FILE, "r") as f:
            data = json.load(f)
            return data.get("last_seed")
    except:
        return None

def save_seed_state(seed_name):
    """Saves the current seed to the JSON file."""
    with open(STATE_FILE, "w") as f:
        json.dump({"last_seed": seed_name}, f, indent=4)

def get_random_seed():
    """Picks a random .cxi file that isn't the last one played."""
    pattern = os.path.join(UNIVERSE_DIR, "*.cxi")
    seeds = glob.glob(pattern)

    if not seeds:
        print(f"[ERROR] No .cxi files found in {UNIVERSE_DIR}")
        return None

    last_seed_name = load_previous_seed()

    if len(seeds) > 1 and last_seed_name:
        available_seeds = [s for s in seeds if os.path.basename(s) != last_seed_name]
        if not available_seeds:
            available_seeds = seeds
    else:
        available_seeds = seeds

    selected_path = random.choice(available_seeds)
    return selected_path

def kill_emulator():
    """Force closes the emulator on Windows."""
    subprocess.run("taskkill /F /IM azahar.exe 2>nul", shell=True)

def launch_new_run():
    """Logic to pick a seed, save state, and launch."""
    global current_process

    print("Picking new seed...")

    seed_path = get_random_seed()
    if not seed_path:
        return

    seed_name = os.path.basename(seed_path)
    save_seed_state(seed_name)

    print(f"Launching: {seed_name}")
    print(f"Press [{RESET_HOTKEY}] to restart immediately.")

    current_process = subprocess.Popen([AZAHAR_PATH, seed_path])

def on_hotkey_pressed():
    print(f"\n[HOTKEY DETECTED] Resetting run...")
    kill_emulator()

def main():
    # 1. Register the hotkey
    keyboard.add_hotkey(RESET_HOTKEY, on_hotkey_pressed)

    print(f"Supervisor running. Controls:")
    print(f"1. Close Emulator Window -> Auto-loads new seed")
    print(f"2. Press {RESET_HOTKEY} -> Auto-loads new seed")

    # 2. Initial Launch
    launch_new_run()

    # 3. Monitor Loop
    try:
        while True:
            time.sleep(1)

            if current_process and current_process.poll() is not None:
                print("[Event] Emulator closed. Restarting...")
                launch_new_run()

    except KeyboardInterrupt:
        print("\nExiting Supervisor.")

if __name__ == "__main__":
    main()
