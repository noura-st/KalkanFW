#!/bin/sh
# OPNsense 26.7 (FreeBSD 15.1) yük testi monitörü
# 5 saniyede bir: CPU %, kullanılan RAM (MB), pf state sayısı, arayüz hızları (kbps)
# Kullanım: sh monitor_opnsense.sh [ornek_sayisi] [cikti.csv]
ITER=${1:-720}
OUT=${2:-/root/loadtest.csv}

echo "ts,cpu_pct,mem_used_mb,pf_states,em0_kbps,em1_kbps,em2_kbps" > "$OUT"

rx0=$(netstat -ibn -I em0 | awk '$1=="em0" && $3=="<Link#1>" {print $8; exit}')
tx0=$(netstat -ibn -I em0 | awk '$1=="em0" && $3=="<Link#1>" {print $11; exit}')
rx1=$(netstat -ibn -I em1 | awk '$1=="em1" && $3=="<Link#2>" {print $8; exit}')
tx1=$(netstat -ibn -I em1 | awk '$1=="em1" && $3=="<Link#2>" {print $11; exit}')
rx2=$(netstat -ibn -I em2 | awk '$1=="em2" && $3=="<Link#3>" {print $8; exit}')
tx2=$(netstat -ibn -I em2 | awk '$1=="em2" && $3=="<Link#3>" {print $11; exit}')
prev_cpu=$(sysctl -n kern.cp_time)

i=0
while [ "$i" -lt "$ITER" ]; do
  sleep 5
  now_cpu=$(sysctl -n kern.cp_time)
  cpu=$(awk -v a="$prev_cpu" -v b="$now_cpu" 'BEGIN{
    n=split(b,B," "); m=split(a,A," "); tot=0; idle=0;
    for(j=1;j<=n;j++){ d=B[j]-A[j]; tot+=d; if(j==5) idle=d }
    if(tot>0) printf "%.1f", 100*(tot-idle)/tot; else printf "0"
  }')
  pc=$(sysctl -n vm.stats.vm.v_page_count)
  fr=$(sysctl -n vm.stats.vm.v_free_count)
  ina=$(sysctl -n vm.stats.vm.v_inactive_count)
  mem=$(awk -v a="$pc" -v b="$fr" -v c="$ina" 'BEGIN{printf "%.0f", (a-b-c)*4096/1048576}')

  n_rx0=$(netstat -ibn -I em0 | awk '$1=="em0" && $3=="<Link#1>" {print $8; exit}')
  n_tx0=$(netstat -ibn -I em0 | awk '$1=="em0" && $3=="<Link#1>" {print $11; exit}')
  n_rx1=$(netstat -ibn -I em1 | awk '$1=="em1" && $3=="<Link#2>" {print $8; exit}')
  n_tx1=$(netstat -ibn -I em1 | awk '$1=="em1" && $3=="<Link#2>" {print $11; exit}')
  n_rx2=$(netstat -ibn -I em2 | awk '$1=="em2" && $3=="<Link#3>" {print $8; exit}')
  n_tx2=$(netstat -ibn -I em2 | awk '$1=="em2" && $3=="<Link#3>" {print $11; exit}')

  k0=$(awk -v r0="$rx0" -v t0="$tx0" -v r1="$n_rx0" -v t1="$n_tx0" 'BEGIN{a=r1-r0;b=t1-t0;if(a<0)a=0;if(b<0)b=0;printf "%.0f",(a+b)*8/5/1024}')
  k1=$(awk -v r0="$rx1" -v t0="$tx1" -v r1="$n_rx1" -v t1="$n_tx1" 'BEGIN{a=r1-r0;b=t1-t0;if(a<0)a=0;if(b<0)b=0;printf "%.0f",(a+b)*8/5/1024}')
  k2=$(awk -v r0="$rx2" -v t0="$tx2" -v r1="$n_rx2" -v t1="$n_tx2" 'BEGIN{a=r1-r0;b=t1-t0;if(a<0)a=0;if(b<0)b=0;printf "%.0f",(a+b)*8/5/1024}')
  st=$(pfctl -si | awk '/current entries/ {print $3}')

  echo "$(date +%H:%M:%S),$cpu,$mem,$st,$k0,$k1,$k2" >> "$OUT"
  rx0=$n_rx0; tx0=$n_tx0; rx1=$n_rx1; tx1=$n_tx1; rx2=$n_rx2; tx2=$n_tx2
  prev_cpu=$now_cpu
  i=$((i+1))
done
echo "monitor-done" >> "$OUT"
