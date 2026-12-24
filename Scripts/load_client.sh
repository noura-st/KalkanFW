#!/bin/sh
# LAN istemcisinde (Alpine-LAN) 1 saatlik yük: 4 paralel TCP akışı, 3600 sn
# Kullanım: sh load_client.sh [saniye] [cikti.json]
S=${1:-3600}
OUT=${2:-/tmp/load.json}
nohup iperf3 -c 192.168.20.10 -P 4 -t "$S" -i 60 -J "$OUT" > /tmp/load_client.log 2>&1 &
echo "iperf-started"
