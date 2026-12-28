#!/bin/bash
"$(dirname "$0")/stop.sh" || exit 1
sleep 1
"$(dirname "$0")/start.sh"
