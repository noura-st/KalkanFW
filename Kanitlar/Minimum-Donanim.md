# Minimum Donanım Gereksinimleri (Ölçüme Dayalı)

**Kaynak:** Bu çalışmada yapılan ölçümler (OPNsense 26.7, 1 vCPU / 1 GB RAM, Aralık 2026)

| Bileşen | Minimum (test edildi) | Önerilen | Gerekçe (ölçüm) |
|---|---|---|---|
| CPU | x86-64, 1 çekirdek | 2 çekirdek (AES-NI VPN için) | 1 vCPU'da **~150–160 Mbit/s stateful yönlendirme, %99–100 CPU**; 3600 sn yük testinde çökme yok |
| RAM | 1 GB | 2 GB (IDS/Suricata için 4 GB) | Yük altında **350–550 MB** kullanım; 1 GB ile OOM/swap yok |
| Disk | 8 GB | 16–32 GB SSD | OPNsense kurulumu ~1,5–2 GB + loglar; Alpine RAM-live 37 MB |
| NIC | 2× Gigabit (WAN + LAN) | 3× Gigabit (DMZ) | em/e1000 ve Intel çipli NIC önerilir; USB NIC'ler yük altında risklidir |
| Güç | ≤25 W | ≤15 W (pasif soğutma) | Thin client ölçümleri: T620 Plus boşta 5–6 W, maksimum 10–11 W |
| Port | 2 | 3 | WAN/LAN/DMZ; yönetilen switch ile VLAN kullanılarak 2 porta indirilebilir |

## Ölçüm özeti (VM, 15–16 Aralık 2026)

| Metrik | Ölçülen |
|---|---|
| Stateful throughput (tek akış) | 159 Mbit/s (%99 CPU) |
| 4 paralel akış (3600 sn) | Çökme yok; CPU %100, RAM 350–550 MB, state maksimum 343 |
| Kurulum ve yapılandırma | OPNsense UFS, 1 GB RAM ile kuruldu |
| Servisler | SSH, HTTPS GUI, DNS, DHCP, DNAT, hız limiti |
| Kararlılık | 1 saatlik yük + 7 senaryo + yeniden başlatma: tümü PASS |

## Donanım seçim kriterleri (öncelik sırasıyla)

1. **x86-64 mimari** (OPNsense/FreeBSD uyumu) — ARM seçilirse geçişli destek gerekir.
2. **En az 2 Ethernet portu** (3. port DMZ için; yoksa VLAN ve yönetilen switch gerekir).
3. **AES-NI** (WireGuard/IPsec planlanıyorsa; HP T620 Plus GX-420CA destekler).
4. **Pasif soğutma / ≤15 W** (7/24 çalışma için enerji maliyeti; bkz. `Enerji-Maliyet-Modeli.md`).
5. **İkinci el bulunabilirlik ve fiyat** (thin client pazarı yaygın; 2.500–2.650 TL).
6. **M.2/SATA yuvası** (SSD için; CF/hafıza kartı yerine SSD daha dayanıklıdır).
7. **SoC yerine standart PCIe** (NIC eklenebilmesi için T620 Plus modeli gereklidir).
