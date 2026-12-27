# Rubric Uyumluluk ve Kanıt Haritası (KalkanFW)

Bu dosya, değerlendirme ölçütlerinin projede nerede ve hangi kanıtla karşılandığını gösterir.
Yollar bu depoya göredir (`KalkanFW` = depo kökü). Rapor bölüm numaraları
`Rapor/KalkanFW-Rapor.pdf` (Ağ ve Bilgi Güvenliği Araştırma Projesi Raporu şablonu, 7 sayfa)
esas alınarak verilmiştir.

## 1) Mimari Şema

| Ölçüt | Karşılık | Kanıt |
|---|---|---|
| Bölgeler, IP planı | WAN 192.168.5.0/24 · LAN 192.168.10.0/24 · DMZ 192.168.20.0/24 | Rapor §3, Şekil 3.1; `Resimler/Sekil1-Mimari-Sema.svg` (PNG: aynı ad) |
| Trafik akışı | A–D akışları ve yönler | Rapor §3, Şekil 3.1; şema üzerindeki A/B/C/D okları |
| Güvenlik kontrol noktaları | WAN default deny+log, bölge politikası, DNAT, SSH kısıtı, rate-limit, IPv6 kapalı | Rapor §2.1, §3; `Kanitlar/pf-kurallari.txt` |
| Tasarım gerekçesi | DMZ'nin ayrı L2 segment olması, en az yetki, yönetim düzleminin ayrılması | Rapor §2.1 ve §3 |

## 2) Yapılandırma

| Ölçüt | Karşılık | Kanıt |
|---|---|---|
| Tekrarlanabilir komutlar / ekran görüntüleri | Kurulum ve test komutları; API ile kural oluşturma adımları; VM'lerin RAM-live başlatma komutları | `Scripts/README.md`, `Scripts/*.sh`, `Scripts/*.py`; `Kanitlar/t4_dmz_lan2.png` |
| Her ayarın nedeni | Kural gerekçe tablosu ve sertleştirme gerekçeleri | Rapor §3; `Kanitlar/pf-kurallari.txt` |
| Güvenli varsayılanlar | Varsayılan deny + log; WAN'da SSH/HTTPS kapalı; SSH yalnız LAN + yönetici IP; IPv6 kapalı; blockpriv/bogons | Rapor §3; `Kanitlar/OPNsense-Config.xml`, `Kanitlar/pf-kurallari.txt` |
| Yapılandırma yedeği | `/conf/config.xml` (parola özeti maskeli kopya) | `Kanitlar/OPNsense-Config.xml` |

## 3) Test ve Ölçüm

| Ölçüt | Karşılık | Kanıt |
|---|---|---|
| En az 5 senaryo | **7 senaryo** (T1–T7) | Rapor §4, Tablo 4.1; `Kanitlar/Test-Sonuclari.md` |
| Beklenen/gerçekleşen tablosu | T1–T7 tablosu; yük testi tablosu | Rapor §4, Tablo 4.1 ve Tablo 4.2 |
| Sayısal ölçümler | ping kayıp/RTT, iperf3 Mbit/s, CPU %, RAM MB, pf state, HTTP OK/FAIL, WAN 12/12 | Rapor §4, Tablo 4.1–4.2; `Kanitlar/YukTesti-ozet.txt` |
| Kanıt (log, pcap, çıktı) | nmap/curl/ping/iperf3 çıktıları; OPNsense filtre logu; tcpdump pcap; ekran görüntüsü | `Kanitlar/t1_wan_lan_nmap.txt`, `t1_wan_syn.pcap`, `filterlog_tail.txt`, `t2_wan_dmz.txt`, `t3_lan_dmz.txt`, `t4_dmz_lan_log.txt`, `t4_dmz_lan.png`, `t4_dmz_lan2.png`, `t5_ping.txt`, `t5_wget8080.txt`, `t5_iperf8000.txt`, `t5_firewall_log.txt`, `t6_ratelimit.txt` |
| 1 saatlik yük testi | 3600 sn, 4 paralel akış; ek ping/HTTP/WAN gözlemleri | Rapor §4, Tablo 4.2; `Kanitlar/YukTesti-iperf3.json`, `YukTesti-monitor.csv`, `YukTesti-ping.log`, `YukTesti-web.log`, `YukTesti-wan.log` |
| Karakterizasyon | Tek akış 159 Mbit/s; 60 sn / 4 akış 120 sn testleri | `Kanitlar/Karakterizasyon-tek-akis-60sn.txt`, `Karakterizasyon-4-akis-120sn.txt`; Rapor §4 |

## 4) Rapor (Ağ ve Bilgi Güvenliği Araştırma Projesi Raporu)

| Ölçüt | Karşılık |
|---|---|
| Amaç | Rapor §1 — atıl donanımın üç bölgeli güvenlik duvarına dönüştürülebilirliğinin ölçülmesi |
| Kavramsal çerçeve ve literatür | Rapor §2 (2.1 Temel Kavramlar, 2.2 Alandaki Mevcut Çalışmalar, Tablo 2.1) |
| İnceleme ve yöntem | Rapor §3 + Şekil 3.1 (gömülü mimari şema) |
| Bulgular ve değerlendirme | Rapor §4 (Tablo 4.1, Tablo 4.2; 4.1 Güçlü ve Zayıf Yönler, 4.2 Gelecekteki Gelişmeler) |
| Sonuç | Rapor §5 |
| Kaynakça | Rapor KAYNAKLAR — IEEE biçiminde 8 kaynak; metinde geçiş sırasına göre numaralı |
| Dil ve biçim | Türkçe; A4, Times New Roman 12 pt (başlıklar 14/13 pt kalın), 1,5 satır aralığı, 6 nk paragraf aralığı, iki yana yaslı; kapak + İÇİNDEKİLER + Özet + bölümler + KAYNAKLAR; 7 sayfa, kapak ve kaynaklar hariç 5 sayfa; Özet 152 kelime; tablo/şekil numaralı ve metinde atıflı; Yapay Zekâ kullanım notu içerir |
| Dosya | `Rapor/KalkanFW-Rapor.pdf` (asıl), `Rapor/KalkanFW-Rapor.docx` (düzenlenebilir), `Rapor/BMG_Nur_Satilmis_224410092_KalkanFW.pdf` (teslim kopyası) |

## 5) Demo

- Sessiz demo: [`Demo/demo.mp4`](Demo/demo.mp4) (3:22, 201,6 sn; 1920×1080, H.264, ses yok, ~1,76 MB).
- Video akışı: [`Demo/README.md`](Demo/README.md) — kural özeti, T1/T2/T4 canlı testler,
  T5/T6 kanıtları, 1 saatlik yük testi özeti, enerji/maliyet.
- Testlerin tüm adımları [`Scripts/README.md`](Scripts/README.md) içinde komutlarıyla
  tekrarlanabilir durumdadır; ekran görüntüleri ve çıktılar `Kanitlar/` altındadır.

## 6) Hocanın "DİKKAT EDİLECEK NOKTALAR" tablosu ↔ bu proje

| Bileşen / kural | Tablodaki genel öneri | Bu projede | Açıklama |
|---|---|---|---|
| Sanallaştırma | VMware Workstation / VirtualBox / Proxmox; ≥16 GB RAM, 4 çekirdek | VMware Workstation 26.0.1; 16 GB RAM, 4 çekirdek/8 iş parçacığı | Uyumlu |
| Firewall VM | OPNsense vb.; ≥2 vCPU, 2 GB (IDS/IPS'de 4 GB) | OPNsense 26.7; **1 vCPU, 1 GB** | Proje konusu "düşük kaynaklı VM (1 vCPU, 1 GB)" istediği için **bilinçli**; rapor §1 ve §4.1 |
| İstemci/sunucu VM | Ubuntu Server / Windows 10/11 | Alpine Linux 3.25 (RAM-live, 384 MB) | Yavaş bağlantı nedeniyle pratik seçim; roller (web, iperf3, SSH, ping) karşılandı; rapor §3 |
| Saldırı/hedef VM | Kali, Metasploitable, DVWA; izole ağ | Kali Linux 2026.3 (izole VMnet8); DMZ'de Alpine web+iperf3 hedef | Uygun; Metasploitable/DVWA konu gereği yok |
| Ölçüm/analiz | iperf3, nmap, hping3, tcpdump, Wireshark, tcpreplay | iperf3, nmap, hping3, tcpdump (pcap), Wireshark | Uygun; tcpreplay kullanılmadı |
| Algılama/log | Suricata, Zeek, ELK/Graylog, Wazuh (IDS/SIEM projeleri) | OPNsense filterlog (güvenlik duvarı logu) | Proje IDS/SIEM değil; raporda §4.2'de öneri olarak Suricata var |
| Standart topoloji | Internet (simüle NAT) → Firewall (WAN) → LAN, DMZ | VMware NAT → OPNsense WAN → LAN + DMZ | Birebir uyumlu |
| Etik kural 1 | Saldırı/taramalar yalnız izole sanal ağda | VMnet1/2/8 izole lab; dış ağa trafik yok | Uyumlu |
| Etik kural 2 | Hazır zararlı yazılım yok; standart araçlar | nmap, hping3, curl, iperf3, ping, tcpdump | Uyumlu |
| Etik kural 3 | Sürümler, test tarihleri; gerçek IP/parola/lisans maskeli | Özet, §3, KAYNAKLAR; `Kanitlar/OPNsense-Config.xml`: OPNsense 26.7 (FreeBSD 15.1), Alpine Linux 3.25 (RAM-live), Kali Linux 2026.3, test tarihleri 15–16 Aralık 2026; parola özeti maskeli | Uyumlu |

## 7) Özet

- **Zorunlu tüm ölçütler** karşılanmıştır: mimari, yapılandırma, ≥5 test (7 test),
  Ağ ve Bilgi Güvenliği Araştırma Projesi Raporu şablonuna uygun 7 sayfalık rapor
  (kapak ve kaynaklar hariç 5 sayfa).
- **İki bilinçli fark** vardır ve raporda açıklanmıştır: firewall VM'inin 1 vCPU / 1 GB
  olması (proje konusu gereği; §1 ve §4.1) ve istemci/sunucu VM'lerinin Alpine olması
  (yavaş internet + düşük kaynak hedefi; §3).
- Kanıt dosyalarının tam listesi için: [`Kanitlar/README.md`](Kanitlar/README.md).
