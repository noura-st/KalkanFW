# KalkanFW — Eski PC / Mini PC Üzerinde Düşük Maliyetli Firewall Cihazı

Atıl bir x86/mini PC'nin açık kaynak bir güvenlik duvarı cihazına dönüştürülmesinin
**uygulanabilirliğini ölçerek kanıtlayan** final projesi. Güvenlik duvarı, proje şartnamesindeki
"düşük kaynaklı VM (1 vCPU, 1 GB)" koşuluyla **OPNsense 26.7** üzerinde kuruldu; WAN, LAN ve DMZ
olmak üzere üç bölgeli ağ, durum bilgili (stateful) kurallar, port yönlendirme (DNAT), hız limiti
ve loglama yapılandırıldı. 7 güvenlik senaryosu ve **1 saatlik kesintisiz yük testi** koşuldu.

> **Teslim dosyaları (önce bunlara bakın):**
> - Rapor (PDF, 7 sayfa; Ağ ve Bilgi Güvenliği Araştırma Projesi Raporu şablonu — kapak ve kaynaklar hariç 5 sayfa): [`Rapor/KalkanFW-Rapor.pdf`](Rapor/KalkanFW-Rapor.pdf)
> - Rapor (Word, düzenlenebilir): [`Rapor/KalkanFW-Rapor.docx`](Rapor/KalkanFW-Rapor.docx)
> - Teslim kopyası (BMG_Ad_Soyad_OgrenciNo_KonuNo biçimi): [`Rapor/BMG_Nur_Satilmis_224410092_KalkanFW.pdf`](Rapor/BMG_Nur_Satilmis_224410092_KalkanFW.pdf)
> - Kayıtlı demo (sessiz, 3:22): [`Demo/demo.mp4`](Demo/demo.mp4) · [açıklama](Demo/README.md)
> - Rubrik uyum haritası: [`Rubric-Uyumluluk.md`](Rubric-Uyumluluk.md)
> - Tüm kanıtlar: [`Kanitlar/`](Kanitlar/) · Tekrar üretme betikleri: [`Scripts/`](Scripts/)

## Tek bakışta sonuçlar

| Ölçüt | Sonuç |
|---|---|
| Kurulum | OPNsense 26.7 (FreeBSD 15.1), **1 vCPU / 1 GB RAM / 16 GB disk**, 3 NIC (WAN/LAN/DMZ) |
| Güvenlik testleri | **7 / 7 PASS** (T1–T7) — beklenen/gerçekleşen tablo rapor §4, Tablo 4.1 |
| 1 saatlik yük testi | **3600 sn, çökme/kesinti yok**; 4 paralel TCP akışı (~1,60 GB) |
| CPU / RAM (yük altında) | CPU **%100'e** ulaştı (1 vCPU); RAM **350–550 MB** (1 GB altında, OOM yok) |
| pf state | ort. 37, **maks. 343** (taşma yok) |
| Yük altında servisler | HTTP **148 OK / 1 FAIL**; WAN yayımlı port **12/12 = HTTP 200** |
| Uygulama eşiği (karakterizasyon) | Tek akışta **~159 Mbit/s** (CPU ~%99–100); uzun doygunlukta kuyruk şişmesi (10–50 sn RTT) |
| Enerji (model) | HP T620 Plus: **~284 TL/yıl** (10 W ort., 3,24 TL/kWh); eski masaüstü: ~1.560 TL/yıl |
| Maliyet (BOM) | HP T620 Plus + NIC + SSD ≈ **3.600–4.250 TL**; TP-Link ER605: 5.362–7.628 TL; UTM: + yıllık lisans |
| Test tarihleri | 15–16 Aralık 2026 (lab saati UTC) |

## Mimari

![Mimari şema](Resimler/Sekil1-Mimari-Sema.png)

- **WAN** `192.168.5.0/24` (VMware NAT): firewall `192.168.5.128` (DHCP), saldırgan Kali `192.168.5.130`.
- **LAN** `192.168.10.0/24` (host-only VMnet1): firewall `192.168.10.1`, istemci `192.168.10.10`, yönetim host `192.168.10.2`.
- **DMZ** `192.168.20.0/24` (host-only VMnet2): firewall `192.168.20.1`, web+iperf3 sunucusu `192.168.20.10`.
- Kaynak: [`Resimler/Sekil1-Mimari-Sema.svg`](Resimler/Sekil1-Mimari-Sema.svg) (PNG: aynı klasör).

### Kural seti (özet)

| Trafik | Politika | Gerekçe |
|---|---|---|
| Varsayılan | **drop + log** | Kapalı varsayılan (default deny) |
| LAN → WAN | TCP 80,443 · UDP 53,123 · ICMP echo | Yalnız gerekli çıkış |
| LAN → DMZ | TCP 80,443,5201 · ICMP echo | Web + ölçüm |
| DMZ → WAN | TCP 80,443 · UDP 53,123 | Sınırlı güncelleme çıkışı |
| **DMZ → LAN** | **BLOCK + log** | Yatay hareket engeli (izolasyon) |
| WAN → DMZ | **DNAT 8080 → 192.168.20.10:80** | Tek yayımlanmış servis |
| WAN → LAN / FW | BLOCK (varsayılan) | İç ağ ve yönetim kapalı |
| Yönetim | SSH yalnız LAN, yönetici IP (`192.168.10.2`) | Yönetim düzlemi kısıtı |
| Rate-limit | `max-src-conn 500`, `100 bağlantı/60 sn`, aşım → `virusprot` | Bağlantı fırtınası koruması |
| Sertleştirme | IPv6 kapalı; WAN'da SSH/HTTPS kapalı; log hız sınırlı | Saldırı yüzeyini küçültme |

Tam kural dökümü: [`Kanitlar/pf-kurallari.txt`](Kanitlar/pf-kurallari.txt) ·
yapılandırma: [`Kanitlar/OPNsense-Config.xml`](Kanitlar/OPNsense-Config.xml) (parola özeti maskeli).

## Test sonuçları (özet)

| ID | Senaryo | Gerçekleşen | Sonuç |
|---|---|---|---|
| T1 | WAN → LAN sızma (nmap) | 4/4 port **filtered**, 0 açık; filtre logu + pcap | PASS |
| T2 | WAN → DMZ yayımlanan servis | HTTP **200 "DMZ web test"**; yalnız 8080 açık | PASS |
| T3 | LAN → DMZ izinli erişim | 0% kayıp (~1,9 ms), HTTP 200, **159 Mbit/s** | PASS |
| T4 | DMZ → LAN izolasyon | ping **100% kayıp**, HTTP timeout, 22 kapalı | PASS |
| T5 | LAN → WAN port kontrolü | ping 0% kayıp; 8080 ve 8000 engelli (timeout) + filtre logunda 12 blok satırı | PASS |
| T6 | Bağlantı fırtınası + hız limiti | kaynak `virusprot`a alındı; **ikinci kaynak 200**, asıl kaynak bloklu; flush sonrası düzeldi | PASS |
| T7 | Yeniden başlatma kalıcılığı | SSH, WAN port-forward, LAN→DMZ HTTP tümü geri geldi | PASS |

Öne çıkan bulgu: **T4 sırasında test, kural boşluğunu yakaladı** — DMZ→WAN web kuralının
hedefi "any" olduğu için DMZ→LAN:80'e de izin veriyordu. Açık "DMZ→LAN BLOCK (log)" kuralı
eklendi ve T4 yeniden koşuldu. Ayrıntı rapor §4.

## 1 saatlik yük testi (3600 sn)

- Yük: `iperf3 -c 192.168.20.10 -P 4 -t 3600` (Alpine-LAN → firewall → Alpine-DMZ)
- Kayıtlar: [iperf3 JSON](Kanitlar/YukTesti-iperf3.json) · [monitor CSV](Kanitlar/YukTesti-monitor.csv) ·
  [ping log](Kanitlar/YukTesti-ping.log) · [web](Kanitlar/YukTesti-web.log) · [WAN](Kanitlar/YukTesti-wan.log) ·
  [özet](Kanitlar/YukTesti-ozet.txt)
- Sonuçlar: **3600 sn, çökme yok**; gönderilen 1.595.408.384 bayt (~1,60 GB), 72.063 retransmit,
  ortalama 3,5 Mbit/s; ping 3359 yanıt / 241 kayıp (%6,7), ort. RTT 10,2 sn, maks. 50,2 sn;
  HTTP 148 OK / 1 FAIL; WAN 12/12=200.
- Karakterizasyon: tek akışta 159 Mbit/s; 60 sn'de 7,9 Mbit/s (doygunluk sonrası düşüş).
- Yorum: 1 vCPU/1 GB'da kararlılık korunur; sanal e1000 kuyruğu ve AQM olmaması nedeniyle
  uzun süreli doygunlukta bufferbloat / TCP collapse görülür. Üretim önerisi: AQM + 2 çekirdek/2 GB.
- Dürüst not: monitör yük altında 39 örnek alabildi; throughput `iperf3 JSON`'dan hesaplandı
  (CSV'deki arayüz hızı sütunlarında v1 kolon indeksi hatası vardı; rapor hesabında kullanılmadı).

## Enerji ve maliyet (model)

Fiziksel atıl PC bulunmadığından enerji **ölçülmedi**; ServeTheHome / ParkyTowers yayınlanmış
ölçümlerinden ve EPDK 2026 mesken tarifesinden (3,24 TL/kWh, vergiler dahil) model kuruldu:
HP T620 Plus (5–6 W boşta / 10–11 W yükte) → **~284 TL/yıl**; HP T620 → ~312 TL/yıl; eski
masaüstü referansı (~55 W) → ~1.560 TL/yıl. BOM: T620 Plus (2.500–2.650 TL) + NIC (700–900) +
SSD (400–700) = **~3.600–4.250 TL**; 3 yıl toplam ~4.500–5.300 TL. Kaynak ve tablolar:
[`Kanitlar/Enerji-Maliyet-Modeli.md`](Kanitlar/Enerji-Maliyet-Modeli.md) ·
[`Kanitlar/Minimum-Donanim.md`](Kanitlar/Minimum-Donanim.md).

## Depo yapısı

```
KalkanFW\ (bu depo)
├── README.md                    ← bu dosya
├── Rubric-Uyumluluk.md          ← rubrik maddeleri ve kanıt eşlemesi
├── Rapor/                       ← KalkanFW-Rapor.pdf / .docx (Ağ ve Bilgi Güvenliği Araştırma Projesi Raporu şablonunda)
├── Demo/                        ← demo.mp4 (sessiz demo, 3:22) + README
├── Resimler/                    ← logo, Sekil1-Mimari-Sema.svg/.png, T4 ekran görüntüleri
├── Kanitlar/                    ← test çıktıları, loglar, pcap, config, özet tablolar + README
└── Scripts/                     ← monitör, yük, kararlılık, WAN/API betikleri + lab komutları
```

## Şartnameye ve genel öneri tablosuna uyum (önemli açıklamalar)

- **Firewall 1 vCPU / 1 GB:** Proje konusu açıkça "Düşük kaynaklı VM (1 vCPU, 1 GB) veya fiziksel
  eski PC üzerinde kurulum; 1 saatlik yük testi" istediği için bu değer bilinçli seçildi. Hoca'nın
  genel "DİKKAT EDİLECEK NOKTALAR" tablosundaki **≥2 vCPU / 2 GB** önerisi genel bir alt sınırdır
  (IDS/IPS için 4 GB); bu proje konusu gereği daha düşük kaynakla sınırların test edilmesini
  amaçlar ve IDS/IPS içermez. Rapor §1'de bu gerekçe yazılıdır; §4.1'de sınırlılık olarak
  değerlendirilmiştir. Ana makine 16 GB RAM ve
  4 çekirdek/8 iş parçacığı ile genel öneriyi karşılar.
- **İstemci/sunucu VM'leri Alpine Linux 3.25:** Genel tablo Ubuntu Server önerir; internet
  bağlantısı ~50 KB/s olduğundan Ubuntu indirilemedi. Alpine 3.25 RAM-live (384 MB) ile web,
  iperf3, SSH, ping, wget rolleri eksiksiz karşılandı; yük firewall'a binsin diye hafif tercih
  edildi. Rapor §3'te test ortamı bu dağıtımla tanımlanmıştır.
- **IDS/SIEM:** Suricata/Zeek/ELK kapsam dışıdır (proje konusu değil). Loglama OPNsense'in
  yerleşik `filterlog` kaydıyla yapılmıştır; raporda öneri olarak Suricata geçer.
- **Etik kurallar:** Tüm saldırı/tarama testleri izole VMnet1/VMnet2/VMnet8 sanal ağlarında
  yapıldı; gerçek/okul ağına trafik çıkmadı. Hazır zararlı yazılım kullanılmadı (yalnız nmap,
  hping3, curl, iperf3, ping, tcpdump). Rapor/depoda gerçek parola/lisans yok; config'deki parola
  özeti maskelendi. (Bu depo halka açık olabilir diye maskeleme yapıldı.)
- **Metasploitable / DVWA / tcpreplay:** Bu proje konusu gereği kullanılmadı; pcap `tcpdump` ile
  alındı. Bu maddeler zorunlu değildir; istenirse eklenebilir.

## Sürümler ve ortam

OPNsense 26.7 (FreeBSD 15.1) · VMware Workstation 26.0.1 · Kali Linux 2026.3 ·
Alpine Linux 3.25.0 · iperf3 3.22.1 · mini_httpd 1.30 · dropbear 2026.94 ·
host: i7-1165G7, 16 GB RAM, 4 çekirdek/8 iş parçacığı. Test tarihleri: **15–16 Aralık 2026**.
Kurulum adımları ve tüm test komutları: [`Scripts/README.md`](Scripts/README.md).

## Sınırlılıklar ve geliştirilebilir yönler

- Fiziksel atıl PC edinilemedi → enerji ölçülmedi, model kullanıldı (wattmetre ile doğrulanmalı).
- Sanal e1000 kuyrukları ve AQM yokluğu → uzun doygunlukta bufferbloat; gerçek NIC'te daha iyi
  olabilir. Öneriler: fq_codel/AQM, 2 çekirdek/2 GB, Intel NIC.
- Tek düğüm (HA yok), IDS/IPS ve VPN kapsam dışı; öneriler: CARP yedeklilik, Suricata, WireGuard.
- OPNsense VM saati NTP olmadan kaydı, sonra elle senkronlandı; log saatleri ± saat payı içerebilir.
- WAN, VMware NAT ile simüle edildi; gerçek ISP/on-link koşulları test edilmedi.

## Kaynakça ve teşekkür

Kaynakça raporun sonundadır (OPNsense/FreeBSD dokümantasyonu, NIST SP 800-41, ServeTheHome,
ParkyTowers, EPDK tarife özetleri, sahibinden.com, Akakçe, iperf3, nmap, Alpine Wiki).
