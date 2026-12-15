#!/usr/bin/env bash
# Input Lock for Linux (X11, Bash) - for education only.
# Disables all pointer and keyboard devices via `xinput` for a fixed
# duration, then automatically re-enables them. No persistence.
#
# If the script is killed hard (for example with `kill -9`), re-enable
# the devices later with: python3 input-lock.py --restore
#
# Requires: xinput and an X11 session.
# Run it only in a VM or a test machine.

# ============================================================================
#  DURATION: lock time in seconds.
#  Examples: 60 | 300 (5 min) | 600 (10 min)
# ============================================================================
DURATION=600
# ============================================================================

STATE_FILE="/tmp/input-lock-disabled-devices.txt"

if ! command -v xinput >/dev/null 2>&1; then
    echo "xinput not found. Install it: sudo apt install xinput"
    exit 1
fi

: > "$STATE_FILE"

# Collect pointer/keyboard device IDs
while read -r dev_id; do
    [ -z "$dev_id" ] && continue
    name=$(xinput list --name-only "$dev_id" 2>/dev/null) || continue
    case "$name" in
        *[Pp]ointer*|*[Kk]eyboard*|*[Mm]ouse*|*[Tt]ouchpad*|*[Tt]rackpoint*|*[Tt]ablet*)
            echo -e "$dev_id\t$name" >> "$STATE_FILE"
            ;;
    esac
done < <(xinput list --id-only)

if [ ! -s "$STATE_FILE" ]; then
    echo "No input devices found."
    exit 1
fi

count=$(wc -l < "$STATE_FILE")

if [ $((DURATION % 60)) -eq 0 ]; then
    duration_text="$((DURATION / 60)) minutes"
else
    duration_text="$DURATION seconds"
fi

# Always re-enable on exit, interrupt, or termination
cleanup() {
    while IFS=$'\t' read -r dev_id _; do
        [ -n "$dev_id" ] && xinput enable "$dev_id" 2>/dev/null
    done < "$STATE_FILE"
    rm -f "$STATE_FILE"
    echo "Input released."
}
trap cleanup EXIT INT TERM

# Disable the devices
while IFS=$'\t' read -r dev_id _; do
    xinput disable "$dev_id" 2>/dev/null
done < "$STATE_FILE"

echo "Input blocked for $duration_text on $count devices."
sleep "$DURATION"
