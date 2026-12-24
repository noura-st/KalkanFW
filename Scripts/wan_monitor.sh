#!/bin/bash
# WAN'dan (Kali) yayımlı servisin 5 dakikada bir kontrolü: DNAT :8080 -> DMZ :80
for i in $(seq 1 12); do
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 8 http://192.168.5.128:8080/)
  echo "$(date +%T) wan8080_code=$code" >> /tmp/wan_load.log
  sleep 300
done
echo "wan-monitor-done" >> /tmp/wan_load.log
