# Input Lock for Windows (PowerShell) - for education only.
# Blocks mouse and keyboard input for a fixed duration, then automatically
# releases them. No persistence, no startup entries.
#
# Run it only in a VM or a test machine.

# ============================================================================
#  DURATION: lock time in seconds.
#  Examples: 60 | 300 (5 min) | 600 (10 min)
# ============================================================================
$DURATION = 600
# ============================================================================

Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class InputLock {
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool BlockInput(bool fBlockIt);
}
"@

if (-not [InputLock]::BlockInput($true)) {
    Write-Host "BlockInput failed. Run this script as administrator."
    exit 1
}

if (($DURATION % 60) -eq 0) {
    $durationText = "$($DURATION / 60) minutes"
} else {
    $durationText = "$DURATION seconds"
}

Write-Host "Input blocked for $durationText."
Write-Host "To recover early, press Ctrl+Alt+Del, open Task Manager, and end this PowerShell process."

try {
    Start-Sleep -Seconds $DURATION
}
finally {
    [void][InputLock]::BlockInput($false)
    Write-Host "Input released."
}
