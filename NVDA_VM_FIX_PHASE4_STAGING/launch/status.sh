#!/bin/bash
cd "$(dirname "$0")/.."; for f in supervisor/*.pid; do echo -n "$f "; cat $f; ps -p $(cat $f) -o pid,etime,cmd --no-headers; done; cat V36/heartbeat.json V361/heartbeat.json V362/heartbeat.json V37A/heartbeat.json
