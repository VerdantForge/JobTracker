#!/bin/bash

# JobTracker Root Start Script Shortcut
# This is a convenience shortcut to the master start script

exec "$(dirname "$0")/scripts/start.sh" "$@"