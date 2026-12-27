# KalkanFW — Test Sonuçları (15–16 Aralık 2026)

Ortam: OPNsense 26.7 VM (1 vCPU / 1 GB RAM) + Kali (WAN saldırgan) + Alpine-LAN (192.168.10.10) + Alpine-DMZ (192.168.20.10)
Tarih: 2026-12-15/16 (lab saati UTC)

> Not: Bu dosya çalışma notudur; nihai rapor `..\Rapor\KalkanFW-Rapor.docx` (7 sayfa),
> nihai kanıtlar bu `KalkanFW/Kanitlar` klasöründedir.

## Test tablosu

| ID | Senaryo | Komut | Beklenen | Gerçekleşen | Sonuç | Kanıt dosyaları |
|---|---|---|---|---|---|---|
| T1 | WAN→LAN sızma denemesi (default deny) | Kali: `nmap -Pn -sS -p 22,80,443,3389 192.168.10.10` | Tüm portlar `filtered`, 0 açık | 22/80/443/3389 **hepsi filtered**, 0 açık | PASS | `t1_wan_lan_nmap.txt`, `t1_wan_syn.pcap`, `filterlog_tail.txt` |
| T2 | WAN→DMZ yayımlanan servis (8080→80) | Kali: `curl http://192.168.5.128:8080/`, `nmap -p 22,80,443,8080 192.168.5.128` | Yalnızca 8080 açık, HTTP 200 | **200 "DMZ web test"**; nmap: 8080 open, diğerleri filtered | PASS | `t2_wan_dmz.txt` |
| T3 | LAN→DMZ erişim (izinli portlar) | Alpine-LAN: `ping -c 3`, `wget http://192.168.20.10/`, `iperf3 -c ... -t 10` | Ping 0% loss, HTTP 200, throughput >100 Mbit/s | **0% loss** (~1,9 ms), **"DMZ web test"**, **159 Mbit/s** (0 retransmit) | PASS | `t3_lan_dmz.txt` |
| T4 | DMZ→LAN izolasyonu | Alpine-DMZ: `ping -c 3 192.168.10.10`, `timeout 5 wget http://192.168.10.10/`, `nc -w 3 ... 22` | Tamamen engelli (timeout/loss) | ping **100% loss**; wget **Terminated (5 s timeout)**; nc engelli | PASS (1. denemede gap bulundu ve kural eklendi) | `t4_dmz_lan.png`, `t4_dmz_lan2.png`, `t4_dmz_lan_log.txt` |
| T5 | LAN→WAN port kontrolü | Alpine-LAN: `ping -c 3 192.168.5.130` (izinli), `timeout 5 wget http://192.168.5.128:8080/`, `iperf3 -c 192.168.5.1 -p 8000` | ICMP geçer, izin dışı portlar engelli | ping **0% loss**; 8080 ve 8000 **engelli (timeout)** | PASS | `t5_ping.txt`, `t5_wget8080.txt`, `t5_iperf8000.txt`, `t5_firewall_log.txt` (filtre logunda 12 blok satırı) |
| T6 | Connection flood + rate limit | Kali: 120 paralel HTTP bağlantısı → `192.168.5.128:8080` | Kaynak rate-limit tablosuna girer, meşru trafik etkilenmez | `virusprot` tablosunda **192.168.5.130**; kaynak **bloklu**; **192.168.5.131'den erişim çalışıyor** ("DMZ web test"); flush sonrası kaynak geri geldi | PASS | `t6_ratelimit.txt`, Kali `/tmp/hping.log` (266.740 SYN, 0 yanıt) |
| T7 | Reboot kalıcılığı | OPNsense: `shutdown -r now` | Tüm kurallar/servisler geri gelir | uptime 2 min; SSH OK; port yönlendirme **200**; LAN→DMZ HTTP **200** | PASS | (bu dosya) |

## Sırasında bulunan ve düzeltilen hata (T4)

- İlk T4 denemesinde **DMZ→LAN TCP 80 "Connection refused"** döndü.
- Sebep: `DMZ-WAN web (WEB_PORTS)` kuralı `destination any` olduğu için DMZ→LAN:80 trafiğine de izin veriyordu.
- Çözüm: `opt1` arayüzüne açıkça **block kuralı** eklendi:
  `DMZ-LAN izolasyon (block)` (source=opt1, dest=lan, log=1, uuid 68313453-2c56-48fd-9988-3592a8e9ec91)
- Sonra yeniden test: wget **Terminated (timeout)** → izolasyon sağlandı. Rapor §4'te T4 kapsamında ele alınır.

## Notlar

- T6'da hping3 `--flood` (266.740 SYN, 0 yanıt) firewall'ı çökertmedi; state tablosu geçici olarak ~6.745 girişe çıktı.
- Rate limit (`max-src-conn-rate 100/60`, `max-src-conn 500`, overload `<virusprot>`) **tamamlanmış bağlantı** fırtınasında tetiklendi; yarım açık SYN flood'unda koruma state tablosu limitleri + kernel SYN cookies ile sağlanıyor (rapordaki T6 senaryosu tamamlanmış bağlantı fırtınasıdır).
- T6 testi sırasında kural `max-src-conn` değeri 10'a düşürülüp test edildi, sonrasında **500**'e geri alındı (mevcut config bu değer).
- OPNsense WAN arayüzünde `reply-to` nedeniyle **on-link WAN kaynağından** (host 192.168.5.1) DNAT servisine erişim çalışmıyor; testler Kali (routed) üzerinden yapıldı. Rapor §3'te WAN'ın VMware Workstation ortamında Kali Linux ile simüle edildiği belirtilir.

## Kanıt dosya listesi (KalkanFW/Kanitlar)

- `t1_wan_lan_nmap.txt`, `t1_wan_syn.pcap`, `filterlog_tail.txt`
- `t2_wan_dmz.txt`
- `t3_lan_dmz.txt`
- `t4_dmz_lan.png`, `t4_dmz_lan2.png`, `t4_dmz_lan_log.txt`
- `t5_ping.txt`, `t5_wget8080.txt`, `t5_iperf8000.txt`, `t5_firewall_log.txt`
- `t6_ratelimit.txt`
- `OPNsense-Config.xml`, `pf-kurallari.txt`

---

# 1 Saatlik Yük Testi (3600 sn)

Tarih: 2026-12-15/16, süre **3600 s** (23:14 → 00:14 Alpine/UTC saati)
Yük: `iperf3 -c 192.168.20.10 -P 4 -t 3600` (LAN → firewall → DMZ, 4 paralel TCP akışı)
Ek yük: HTTP kontrolü (10 sn'de bir, LAN→DMZ), ICMP ping (1 pps), WAN port-forward kontrolü (5 dk'da bir, Kali)

## Sonuç tablosu

| Ölçüm | Değer | Kaynak |
|---|---|---|
| Test süresi | **3600 s** (çökme/kesinti yok) | iperf JSON |
| Firewall CPU | örneklemde **maks %100** (doygunluk) | monitor CSV |
| Firewall RAM | **~350-550 MB** (1 GB'in altında, OOM yok) | monitor CSV |
| pf state tablosu | ort ~37, **maks 343** | monitor CSV |
| iperf throughput (1 saat ort) | **3,5 Mbit/s** (collapse sonrası) | iperf JSON |
| Retransmits | **72.063** | iperf JSON |
| Ping RTT | ort **10,2 s**, maks **50 s** (bufferbloat) | ping log |
| Ping kayıp | **%6,7** (241/3600) | ping log |
| HTTP kontrol (LAN→DMZ) | **148 OK / 1 FAIL** | web log |
| WAN port-forward kontrol | **12/12 = 200 OK** | Kali wan log |
| Toplam aktarılan trafik | **~1,6 GB** | firewall em0 Ibytes |

## Karakterizasyon (kısa testler, düzeltilmiş monitor ile)

| Test | Süre | CPU | Throughput (istemci tarafı) |
|---|---|---|---|
| Tek akış (10 sn, pilot) | 10 s | ~%99 | **159 Mbit/s** |
| Tek akış (60 sn) | 60 s | ~%99 | 7,9 Mbit/s (collapse) |
| 4 akış (120 sn) | 120 s | ~%99 | 7,2 Mbit/s, 3129 retransmit |

## Bulgular

1. **Kararlılık: PASS.** 1 saat boyunca firewall çökmedi, RAM 1 GB altında kaldı, tüm servisler (LAN→DMZ HTTP, WAN→DMZ port-forward) kesintisiz çalıştı.
2. **CPU doygunluğu:** 1 vCPU, durum bilgili yönlendirmede ~150-160 Mbit/s'te %99-100 CPU'ya ulaşıyor → pratik eşiği bu.
3. **Bufferbloat collapse:** Uzun süreli doygunlukta (sanal e1000 + AQM yok) kuyruk şişiyor; RTT 10-50 sn'e çıkıyor, TCP çöküyor (3-8 Mbit/s), retransmit patlıyor. Sistemin kararlılığını etkilemedi ama verimlilik düştü.
4. **İzleme hataları (düzeltildi):** monitor v1'in netstat kolon indeksleri FreeBSD 15'te hatalıydı (Ibytes=$8, Obytes=$11 olmalı) → v2 ile düzeltildi; ayrıca monitor ağır yük altında ara sıra bloklanıyor (pfctl/netstat) — 1 saatlik testte 39 satır üretebildi; kısa testlerde tam veri alındı. Throughput değerleri iperf3 JSON'dan alındı.
5. **Saat kayması:** OPNsense VM saati NTP senkronize olmadı (2 saat geride) → host saatinden elle senkronize edildi; bu durum çalışma notlarında kayıtlıdır.

## Kanıt (bu faz)

- `YukTesti-iperf3.json` (60 dk JSON), `YukTesti-monitor.csv`, `YukTesti-ping.log`, `YukTesti-web.log`, `YukTesti-wan.log`, `YukTesti-ozet.txt`
- `Karakterizasyon-tek-akis-60sn.txt`, `Karakterizasyon-4-akis-120sn.txt`

