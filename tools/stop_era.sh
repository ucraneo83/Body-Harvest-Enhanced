#!/bin/bash
# Stop this project's own emulator test runs (WSL): tools/stop_era.sh
for p in $(pgrep -f 'build_src[.]sh era') $(pgrep -f 'build/era/run-t'); do [ "$p" != $$ ] && [ "$p" != $PPID ] && kill "$p" 2>/dev/null; done
sleep 1; echo "left: $(pgrep -fc 'build/era/run-t')"
