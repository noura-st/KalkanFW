# Kanıt Dizini (Kanitlar/)

Bu klasör raporun iddialarını doğrulayan ham çıktıları ve özet tabloları içerir.
Tüm dosyalar `KalkanFW/Kanitlar` (depo içi `Kanitlar/`) altındadır.

## Özet belgeler

| Dosya | İçerik |
|---|---|
| `Test-Sonuclari.md` | T1–T7 güvenlik senaryoları, T4 vaka çalışması, 1 saatlik yük testi tablosu |
| `YukTesti-ozet.txt` | 3600 sn'lik koşunun sayısal özeti (CPU/RAM/state/ping/HTTP/WAN/iperf3) |
| `Enerji-Maliyet-Modeli.md` | Enerji modeli, BOM, ticari alternatif karşılaştırması, kaynaklar |
| `Minimum-Donanim.md` | Ölçüme dayalı minimum donanım tablosu + seçim kriterleri |
| `OPNsense-Config.xml` | OPNsense yapılandırması — **root parola özeti `***MASKED***` olarak maskelendi** |
| `pf-kurallari.txt` | Etkin pf kural ve NAT dökümü (`pfctl -sr`, `pfctl -sn`) |

## Güvenlik senaryoları (T1–T7)

| ID | Dosya | Ne kanıtlar |
|---|---|---|
| T1 | `t1_wan_lan_nmap.txt`, `t1_wan_syn.pcap`, `filterlog_tail.txt` | WAN'dan LAN'a 4 portun tamamı `filtered`; 10 SYN paketi em1'de yakalandı; firewall logunda blok kayıtları |
| T2 | `t2_wan_dmz.txt` | WAN→DMZ `:8080` → HTTP 200 "DMZ web test"; nmap 8080 open, diğerleri filtered |
| T3 | `t3_lan_dmz.txt` | LAN→DMZ ping 0% kayıp, HTTP 200, iperf3 ~159 Mbit/s (0 retransmit) |
| T4 | `t4_dmz_lan_log.txt`, `t4_dmz_lan.png`, `t4_dmz_lan2.png` | DMZ→LAN ping 100% kayıp, HTTP timeout; BLOCK kuralının filtre logu; ekran görüntüsü |
| T5 | `t5_ping.txt`, `t5_wget8080.txt`, `t5_iperf8000.txt`, `t5_firewall_log.txt` | LAN→WAN ping 0% kayıp; 8080 ve 8000 engelli (zaman aşımı); **filtre logunda 12 blok satırı** (kaynak 192.168.10.10 → 192.168.5.128:8080 ve 192.168.5.1:8000, `em0,match,block`). `t5_ping.txt` tam çıktı; `t5_wget8080.txt` / `t5_iperf8000.txt` istemci tarafı zaman aşımı çıktısı |
| T6 | `t6_ratelimit.txt` | 120 paralel HTTP bağlantısı; `virusprot` tablosuna 192.168.5.130 alındı; aynı kaynak bloklu, 192.168.5.131 erişimi 200; flush ile kurtuldu |
| T7 | `Test-Sonuclari.md` (T7 satırı) | Yeniden başlatma sonrası SSH, WAN port-forward 200, LAN→DMZ HTTP 200 (canlı koşuda doğrulandı) |

## 1 saatlik yük testi

| Dosya | İçerik |
|---|---|
| `YukTesti-iperf3.json` | iperf3 60 dk JSON: 4 paralel akış, 1.595.408.384 bayt (~1,60 GB), 72.063 retransmit, ort. 3,5 Mbit/s |
| `YukTesti-monitor.csv` | OPNsense monitörü; 39 örnek (CPU %100'e ulaştı, RAM 350–486 MB, state maks 343). **Not:** v1 sütun hatası nedeniyle arayüz hızı sütunları 0'dır; throughput iperf3 JSON'undan alınmıştır |
| `YukTesti-ping.log` | 1 pps ping: 3359 yanıt / 241 kayıp (%6,69), ort. RTT 10,2 sn, maks. 50,2 sn |
| `YukTesti-web.log` | 10 sn'de bir HTTP: 148 OK / 1 FAIL |
| `YukTesti-wan.log` | 5 dk'da bir WAN yayımlı port: 12/12 HTTP 200 |
| `Karakterizasyon-tek-akis-60sn.txt` | Tek akış 60 sn: ~7,9 Mbit/s (doygunluk sonrası) |
| `Karakterizasyon-4-akis-120sn.txt` | 4 akış 120 sn: ~7,2 Mbit/s, 3129 retransmit |

## Dürüst notlar (kanıt okurken)

- OPNsense config'deki root parola **özeti** halka açık depoda maskelendi (`***MASKED***`);
  orijinal yedek çalışma laboratuvarında durur (bu depoya konmadı).
- T5'in istemci çıktıları (`t5_wget8080.txt`, `t5_iperf8000.txt`) yalnız zaman aşımı/eksik çıktı
  içerir; engelleme kanıtı artık OPNsense filtre logundaki 12 blok satırıyla (`t5_firewall_log.txt`)
  ve `t5_ping.txt` ile birlikte sunulmaktadır.
- `t6_ratelimit.txt` koşu sonrası yazılmış özet bir kanıt dosyasıdır; `virusprot` tablosu ve
  kaynak bazlı blok davranışı test adımlarıyla (`Scripts/README.md`) yeniden üretilebilir.
- Enerji verileri ölçüm değil, kaynaklı modelledir (fiziksel cihaz yoktu).
