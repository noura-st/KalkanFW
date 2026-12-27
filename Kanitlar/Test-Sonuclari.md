# KalkanFW — Test Sonuçları

**Test tarihleri:** 15–16 Aralık 2026 (laboratuvar saati, UTC)

**Ortam:** OPNsense 26.7 (1 vCPU / 1 GB RAM) · Kali Linux (WAN) · Alpine-LAN (192.168.10.10) · Alpine-DMZ (192.168.20.10)

## Güvenlik testleri

| ID | Senaryo | Komut | Beklenen | Gerçekleşen | Sonuç | Kanıt |
|---|---|---|---|---|---|---|
| T1 | WAN→LAN sızma denemesi | Kali: `nmap -Pn -sS -p 22,80,443,3389 192.168.10.10` | Tüm portlar `filtered`, 0 açık | 22/80/443/3389 **hepsi filtered**, 0 açık | PASS | `t1_wan_lan_nmap.txt`, `t1_wan_syn.pcap`, `filterlog_tail.txt` |
| T2 | WAN→DMZ yayımlanan servis | Kali: `curl http://192.168.5.128:8080/`, `nmap -p 22,80,443,8080 192.168.5.128` | Yalnızca 8080 açık, HTTP 200 | **200 "DMZ web test"**; nmap: 8080 open, diğerleri filtered | PASS | `t2_wan_dmz.txt` |
| T3 | LAN→DMZ izinli erişim | Alpine-LAN: `ping -c 3`, `wget http://192.168.20.10/`, `iperf3 -c 192.168.20.10 -t 10` | Ping 0% kayıp, HTTP 200, throughput >100 Mbit/s | **0% kayıp** (~1,9 ms), HTTP 200, **159 Mbit/s** (0 retransmit) | PASS | `t3_lan_dmz.txt` |
| T4 | DMZ→LAN izolasyonu | Alpine-DMZ: `ping -c 3 192.168.10.10`, `timeout 5 wget http://192.168.10.10/`, SSH denemesi | Tamamen engelli (timeout/loss) | Ping **100% kayıp**; wget **Terminated (5 s timeout)**; SSH engelli | PASS | `t4_dmz_lan.png`, `t4_dmz_lan2.png`, `t4_dmz_lan_log.txt` |
| T5 | LAN→WAN port kontrolü | Alpine-LAN: `ping -c 3 192.168.5.130`, `timeout 5 wget http://192.168.5.128:8080/`, `iperf3 -c 192.168.5.1 -p 8000` | ICMP geçer, izin dışı portlar engelli | Ping **0% kayıp**; 8080 ve 8000 **engelli (timeout)**; logda 12 blok satırı | PASS | `t5_ping.txt`, `t5_wget8080.txt`, `t5_iperf8000.txt`, `t5_firewall_log.txt` |
| T6 | Bağlantı fırtınası ve hız limiti | Kali: 120 paralel HTTP bağlantısı → `192.168.5.128:8080` | Kaynak rate-limit tablosuna girer, diğer kaynaklar etkilenmez | `virusprot` tablosunda **192.168.5.130**; kaynak bloklu; **192.168.5.131 → HTTP 200**; flush sonrası düzelme | PASS | `t6_ratelimit.txt` |
| T7 | Yeniden başlatma kalıcılığı | OPNsense: `shutdown -r now` sonrası kontroller | Tüm kurallar ve servisler geri gelir | SSH, WAN port-forward **200**, LAN→DMZ HTTP **200** | PASS | `Test-Sonuclari.md` (bu dosya) |

## T4 vaka analizi

- İlk T4 koşumunda ping %100 kayıpla engellenirken DMZ→LAN HTTP isteği **"Connection refused"** döndü.
- Kök neden: DMZ→WAN web kuralının hedefinin `any` olması nedeniyle DMZ→LAN:80 trafiğinin de izinli olması.
- Düzeltme: `opt1` arayüzüne açık **DMZ→LAN blok kuralı** eklendi (`uuid 68313453-2c56-48fd-9988-3592a8e9ec91`).
- Yeniden testte HTTP isteği zaman aşımına uğradı; filtre logu yeni kuralı doğruladı.

## 1 saatlik yük testi (3600 sn)

**Yük:** `iperf3 -c 192.168.20.10 -P 4 -t 3600` (Alpine-LAN → OPNsense → Alpine-DMZ)

**Tarih:** 15–16 Aralık 2026, 23:14 → 00:14 (UTC)

| Ölçüm | Sonuç |
|---|---|
| Test süresi | **3600 s** (çökme veya servis kesintisi yok) |
| Firewall CPU (1 vCPU) | Örneklemde maksimum **%100** (doygunluk) |
| Firewall RAM | **~350–550 MB** (1 GB altında, OOM yok) |
| pf state tablosu | Ortalama ~37, **maksimum 343** |
| iperf3 ortalama throughput | **3,5 Mbit/s** (doygunluk sonrası) |
| Yeniden iletim | **72.063** |
| Ping (1 pps) | **3359 yanıt / 241 kayıp (%6,7)**; RTT ort. **10,2 sn**, maks. **50,2 sn** |
| HTTP kontrolü (10 sn'de bir) | **148 OK / 1 FAIL** |
| WAN port-forward kontrolü (5 dk'da bir) | **12/12 HTTP 200** |
| Aktarılan veri | **~1,60 GB** |

## Karakterizasyon testleri

| Test | Süre | CPU | Throughput |
|---|---|---|---|
| Tek akış (pilot) | 10 sn | ~%99 | **159 Mbit/s** |
| Tek akış | 60 sn | ~%99 | 7,9 Mbit/s |
| 4 paralel akış | 120 sn | ~%99 | 7,2 Mbit/s, 3129 retransmit |

## Değerlendirme notları

1. **Kararlılık:** 3600 sn boyunca firewall çökmedi; RAM 1 GB altında kaldı; LAN→DMZ HTTP ve WAN→DMZ port-forward hizmetleri kesintisiz çalıştı.
2. **CPU sınırı:** 1 vCPU, durum bilgili yönlendirmede ~150–160 Mbit/s düzeyinde %99–100 CPU'ya ulaştı; bu değer pratik üst sınır olarak değerlendirildi.
3. **Bufferbloat:** Uzun süreli doygunlukta sanal e1000 arayüzü ve AQM yokluğu nedeniyle RTT 10–50 sn'ye çıktı, TCP akışı 3–8 Mbit/s'ye düştü.
4. **İzleme:** Monitör v1'deki netstat kolon indeksi hatası v2'de düzeltildi; 1 saatlik koşuda 39 örnek kaydedilebildi. Throughput değerleri iperf3 JSON çıktısından hesaplandı.
5. **Saat senkronizasyonu:** OPNsense VM saati NTP olmadan 2 saat geride kaldı; koşu öncesinde host saatine göre elle senkronlandı.
