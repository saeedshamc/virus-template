# Input Lock for Windows (Python) - for education only.
# Blocks mouse and keyboard input for a fixed duration, then automatically
# releases them.
#
# Safety features:
#   - Never persists: nothing is copied to startup or registry.
#   - Auto-releases after DURATION seconds.
#   - Ctrl+Alt+Del / secure attention sequence is always available.
#
# Run it only in a VM or a test machine.

import ctypes
import sys
import tkinter as tk

user32 = ctypes.windll.user32

# ============================================================================
#  DURATION: lock time in seconds.
#  Examples: 60 = 1 minute | 5 * 60 = 5 minutes | 10 * 60 = 10 minutes
# ============================================================================
DURATION = 10 * 60
# ============================================================================


def block_input(block: bool) -> bool:
    # BlockInput returns nonzero on success. It requires the calling
    # process to have the same or higher integrity level as the foreground.
    return bool(user32.BlockInput(block))


def duration_text(seconds: int) -> str:
    if seconds >= 60 and seconds % 60 == 0:
        return f"{seconds // 60} minutes"
    return f"{seconds} seconds"


def show_overlay(duration: int) -> None:
    root = tk.Tk()
    root.attributes("-fullscreen", True)
    root.attributes("-topmost", True)
    root.configure(bg="black")
    label = tk.Label(
        root,
        text="Input locked.",
        fg="white",
        bg="black",
        font=("Consolas", 32),
    )
    label.pack(expand=True)

    remaining = duration

    def tick() -> None:
        nonlocal remaining
        if remaining <= 0:
            root.destroy()
            return
        label.config(
            text=f"Input locked.\nRemaining: {remaining} seconds"
        )
        remaining -= 1
        root.after(1000, tick)

    tick()
    root.mainloop()


def main() -> None:
    if not block_input(True):
        print("BlockInput failed. Run as administrator or on the console session.")
        sys.exit(1)

    print(f"Input blocked for {duration_text(DURATION)}.")

    try:
        # Keep the overlay on the thread that owns the Tk mainloop.
        show_overlay(DURATION)
    finally:
        block_input(False)
        print("Input released.")


if __name__ == "__main__":
    main()
