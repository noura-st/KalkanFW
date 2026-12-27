# Enerji Tüketimi ve Maliyet Modeli (KalkanFW)

Tarih: 2026-12-16 · Not: Fiziksel atıl PC bu çalışmada mevcut olmadığından tüketim
**ölçülmemiş, yayınlanmış ölçüm verileri üzerinden modellenmiştir** (sınırlılık).
Sanal makine ölçümü cihaz enerjisi yerine geçmez; ana makine tüketimi ölçülmemiştir.

## 1) Tarife (kaynak: EPDK mesken tarifesinin yayın özetleri, Nisan-Ekim 2026)

- Mesken düşük kademe (≤8 kWh/gün): **3,24 TL/kWh** (vergiler dahil)
- Mesken yüksek kademe (>8 kWh/gün): ~**4,86 TL/kWh**
- 7/24 çalışan bir güvenlik duvarı günlük <1 kWh tükettiğinden **düşük kademe (3,24 TL/kWh)** kullanılır.

## 2) Aday donanım enerji modeli (8.760 saat/yıl)

| Donanım | Boşta (W) | Yük (W) | Ort. W | kWh/yıl | TL/yıl (3,24 TL/kWh) | 3 yıl TL | Kaynak |
|---|---|---|---|---|---|---|---|
| **HP T620 Plus** (GX-420CA, 2× Intel NIC) | 5-6 | 10-11 | 10 | 87,6 | **~284 TL** | ~852 TL | ServeTheHome ölçümü |
| **HP T620** (GX-217GA) | 7-8 | 14-19 | 11 | 96 | ~312 TL | ~937 TL | ParkyTowers/YouTube ölçümü |
| Intel N100 mini PC (tipik) | 6-8 | 20-25 | 12 | 105 | ~340 TL | ~1.020 TL | tipik yayın değeri (ölçüm değil) |
| Eski masaüstü (i5-6500 sınıfı) | 40-60 | 70-100 | 55 | 482 | ~1.560 TL | ~4.680 TL | tipik yayın değeri (ölçüm değil) |

> Üç yıllık enerji maliyeti T620 Plus için ~850 TL, eski masaüstü için ~4.700 TL'dir;
> atıl donanım senaryosunda düşük güçlü thin client belirgin biçimde daha uygundur.

## 3) BOM — önerilen üretim yapılandırması ("atıl donanım" senaryosu)

| Kalem | Adet | Fiyat (TL) | Not / Kaynak |
|---|---|---|---|
| HP T620 Plus (GX-420CA, 4 GB RAM, adaptör dahil) | 1 | 2.500-2.650 | sahibinden.com ilanları, Ara 2026 |
| 2× Gigabit NIC (PCIe quad ikinci el; WAN+LAN+DMZ) | 1 | ~700-900 | Intel 82580/I350 önerisi |
| 16-32 GB M.2 SATA SSD | 1 | 400-700 | log alanı |
| OPNsense 26.7 + dnsmasq + test araçları | - | **0 TL** | açık kaynak |
| Priz wattmetre (enerji doğrulama ölçümü) | 1 | ~400-600 | cihaza dahil değil, ölçüm ekipmanı |
| **Cihaz toplamı** | | **~3.600-4.250 TL** | wattmetre hariç |

İlk yatırım + 3 yıl enerji: ~4.500-5.300 TL

## 4) Ticari alternatiflerle karşılaştırma

| Çözüm | Fiyat | Yıllık maliyet | Not |
|---|---|---|---|
| **Bu çalışma (atıl donanım)** | ~3.600-4.250 TL | ~285 TL enerji | 3 bölge, stateful, logging, port-forward, rate-limit |
| TP-Link ER605 (yeni, TR) | 5.362-7.628 TL | ~0 (az güç) | Akakçe, Ara 2026; SPI firewall, çoklu WAN, VPN; ancak kural/set, DMZ esnekliği ve raporlama sınırlı |
| Kurumsal UTM (FortiGate 40F sınıfı) | çok daha yüksek | **+ yıllık lisans** | katalog bazlı; IPS/AV için abonelik zorunlu |

**Sonuç:** Atıl thin client + açık kaynak çözüm, ilk yatırımı ticari eşdeğerinin
altında tutar ve yıllık işletme maliyeti ~285 TL/yıl seviyesindedir. Kurumsal UTM'de
lisans yıllık tekrar eden maliyettir.

## 5) Sanal laboratuvar ortamının maliyeti

- Donanım: mevcut dizüstü bilgisayar (test platformu) — 0 TL ek maliyet
- Yazılım: 0 TL (OPNsense CE, Alpine Linux, Kali Linux)
- Sanal makinede cihaz enerjisi ölçülemedi → sınırlılık; üretim cihazı için wattmetre ile
  doğrulama önerilir (BOM'da wattmetre bu amaçla listelenmiştir).

## Kaynaklar

- ServeTheHome: "HP T620 Plus Thin Client and Firewall VPN Appliance" (ölçüm: idle ~5-6 W, max 10-11 W)
- ParkyTowers: "HP t620 specifications" (idle ~8 W)
- minilabhq.com: HP T620/T630/T640 power table
- sahibinden.com ilanları (Aralık 2026): HP t620 2.499-2.650 TL
- Akakçe (Aralık 2026): TP-Link ER605 5.362 TL+
- EPDK mesken tarife özetleri (Nisan/Ekim 2026): 3,24 TL/kWh düşük kademe (vergiler dahil)
