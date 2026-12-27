# Scripts — Lab kurulumu, test komutları ve tekrar üretme

Bu klasördeki betikler test sırasında kullanılanların temizlenmiş kopyalarıdır (parola içermez).
Giriş hesapları laboratuvar notlarındadır; rapor ve repoda parola bulunmaz.

## 1) Lab ortamı (VMware Workstation 26.0.1)

| VM | vCPU/RAM/Disk | NIC'ler | Rol |
|---|---|---|---|
| OPNsense 26.7 (FreeBSD 15.1) | 1 vCPU / 1 GB / 16 GB | em0 → VMnet1 (LAN, 192.168.10.1/24) · em1 → VMnet8 (NAT/WAN, DHCP) · em2 → VMnet2 (DMZ, 192.168.20.1/24) | Firewall |
| Alpine-DMZ (3.25, RAM-live) | 1 / 384 MB | eth0 → VMnet2, 192.168.20.10/24, gw 192.168.20.1 | Web + iperf3 sunucusu |
| Alpine-LAN (3.25, RAM-live) | 1 / 384 MB | eth0 → VMnet1, 192.168.10.10/24, gw 192.168.10.1 | İstemci (yük üretici) |
| Kali Linux 2026.3 | 4 / 2 GB | eth0 → VMnet8 (NAT), 192.168.5.130/24 | Saldırgan / WAN testleri |

Sanal ağlar:
- VMnet1 (host-only): 192.168.10.0/24 — host 192.168.10.2 (yönetim).
- VMnet2 (host-only): 192.168.20.0/24 — host adaptörü kapalı (izolasyon).
- VMnet8 (NAT): 192.168.5.0/24 — gateway 192.168.5.2.

WAN arayüzünde `block private networks` lab gereği kapatılmıştır (tüm WAN 192.168.5.0/24 özel ağıdır).
IPv6 devre dışıdır. Kuralların tamamı `../Kanitlar/OPNsense-Config.xml` içinde, etkin pf çıktısı
`../Kanitlar/pf-kurallari.txt` içindedir.

## 2) Alpine VM'lerini RAM-live başlatma (her açılışta)

Alpine 3.25 `alpine-standard-...iso` ile açılır, root konsolda parolasız oturum açılır:

```sh
# Alpine-DMZ (192.168.20.10)
ifconfig eth0 192.168.20.10 netmask 255.255.255.0 up
route add default gw 192.168.20.1

# Alpine-LAN (192.168.10.10)
ifconfig eth0 192.168.10.10 netmask 255.255.255.0 up
route add default gw 192.168.10.1
```

Gerekli paketler RAM'e kurulur (host'ta `apks` HTTP ile paylaşılırsa):
```sh
# Alpine-LAN'de:
wget http://192.168.10.2:8000/iperf3-3.22.1-r0.apk -O /tmp/iperf3.apk
apk add --allow-untrusted --force-non-repository /tmp/iperf3.apk

# Alpine-DMZ'de ek olarak mini_httpd:
wget http://192.168.20.1/mini_httpd.apk -O /tmp/mini_httpd.apk   # test sırasında fw üzerinden
apk add --allow-untrusted --force-non-repository /tmp/mini_httpd.apk
mkdir /var/www; echo "DMZ web test" > /var/www/index.html
mini_httpd -p 80 -d /var/www
iperf3 -s -D
```

## 3) Test betikleri

| Betik | Nerede çalışır | Ne yapar | Çıktı |
|---|---|---|---|
| `monitor_opnsense.sh [ornek] [csv]` | OPNsense | 5 sn'de bir CPU %, RAM MB, pf state, em0/em1/em2 kbps (FreeBSD `netstat -ibn` sütunları: Ibytes=8, Obytes=11, `<Link#1>`) | CSV |
| `load_client.sh [saniye] [json]` | Alpine-LAN | `iperf3 -c 192.168.20.10 -P 4 -t 3600 -i 60 -J` | iperf3 JSON |
| `stability.sh` | Alpine-LAN | 1 pps ping + 10 sn'de bir HTTP kontrolü | `/tmp/ping_load.log`, `/tmp/web_load.log` |
| `wan_monitor.sh` | Kali | 5 dk'da bir `curl http://192.168.5.128:8080/` | `/tmp/wan_load.log` |

1 saatlik koşu (rapor §4, Tablo 4.2) şu sırayla başlatıldı:
```sh
# OPNsense
sh /root/monitor_opnsense.sh 780 /root/loadtest.csv &
# Alpine-LAN
sh /tmp/load_client.sh 3600 /tmp/load.json
sh /tmp/stability.sh
# Kali
nohup bash /tmp/wan_monitor.sh &
```

## 4) 7 güvenlik testi — komutlar ve beklenenler

| ID | Nerede | Komut | Beklenen |
|---|---|---|---|
| T1 | Kali | `nmap -Pn -sS -p 22,80,443,3389 192.168.10.10` | 4/4 `filtered` |
| T2 | Kali | `curl -s http://192.168.5.128:8080/` | `DMZ web test`, 200 |
| T3 | Alpine-LAN | `ping -c 3 192.168.20.10` · `wget http://192.168.20.10/ -O -` · `iperf3 -c 192.168.20.10 -t 10` | 0% kayıp, 200, ~159 Mbit/s |
| T4 | Alpine-DMZ | `ping -c 3 192.168.10.10` · `timeout 5 wget http://192.168.10.10/ -O /dev/null` | %100 kayıp, timeout |
| T5 | Alpine-LAN | `ping -c 3 192.168.5.130` · `timeout 5 wget http://192.168.5.128:8080/ -O /dev/null` · `timeout 8 iperf3 -c 192.168.5.1 -p 8000 -t 2` | ping 0% kayıp; 8080/8000 engelli |
| T6 | Kali | `curl` ile 120 paralel istek: `seq 1 120 \| xargs -P 20 -I{} curl -s -o /dev/null --max-time 5 http://192.168.5.128:8080/` | kaynak `virusprot` tablosuna girer; aynı kaynaktan yanıt yok, ikinci kaynaktan 200 |
| T7 | OPNsense | `shutdown -r now` sonrası testler | kurallar/servisler geri gelir |

T6 sonrası: `pfctl -t virusprot -T show` ve gerekirse `pfctl -t virusprot -T flush`.

## 5) Yapılandırmayı geri yükleme

1. OPNsense web arayüzü → System → Configuration → Backups → `../Kanitlar/OPNsense-Config.xml`
   dosyasını yükle (bu kopyada root parola özeti `***MASKED***` olduğu için yükleme sonrası
   konsoldan yeni yönetici parolası belirle).
2. `pfctl -sr` / `pfctl -sn` ile kuralların geldiğini doğrula.

## 6) API ile kural setini yeniden oluşturma

`add_aliases.py`, `configure_firewall.py` ve `opn.py` (OPNsense REST API istemcisi; parola ortam
değişkeninden okunur) test sırasında kullanılan betiklerdir:

```bash
export OPN_URL=https://192.168.10.1
export OPN_USER=root
export OPN_PASS='<lab-parolasi>'
python3 add_aliases.py          # alias'lar + alias reconfigure
python3 configure_firewall.py   # kurallar + DNAT + apply
```
Cihaz üzerindeki nihai ayarın birebir kopyası için `../Kanitlar/OPNsense-Config.xml` yedeğini
kullanmak daha güvenlidir (API betikleri örnek/tekrar üretim amaçlıdır).

## 7) Bilinen sınırlama

`monitor_opnsense.sh` sürüm 2 (bu dosya) doğru netstat sütunlarını kullanır; 1 saatlik koşuda
CPU doygunluğu SSH komutlarını yavaşlattığından monitör 39 örneği kaydedebildi. Bu yüzden
throughput değerleri `YukTesti-iperf3.json` üzerinden hesaplandı; `YukTesti-monitor.csv`
CPU/RAM/state için kullanılır. Ayrıntı: `../Kanitlar/YukTesti-ozet.txt`.
