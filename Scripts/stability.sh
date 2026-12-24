#!/bin/sh
# LAN istemcisinde kararlılık gözlemi: 1 pps ping + 10 saniyede bir HTTP kontrolü
nohup ping -c 3600 192.168.20.10 > /tmp/ping_load.log 2>&1 &
nohup sh -c 'for i in $(seq 1 360); do if wget -q -O /tmp/web_t.html http://192.168.20.10/ 2>/dev/null; then echo "$(date +%T) OK" >> /tmp/web_load.log; else echo "$(date +%T) FAIL" >> /tmp/web_load.log; fi; sleep 10; done' > /dev/null 2>&1 &
echo "stability-started"
