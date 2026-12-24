# Minimum Donanım Gereksinimleri (ölçüme dayalı)

Kaynak: bu labda yapılan gerçek ölçümler (OPNsense 26.7, 1 vCPU / 1 GB VM, 2026-12)

| Bileşen | Minimum (test edildi) | Önerilen | Gerekçe (ölçüm) |
|---|---|---|---|
| CPU | x86-64, 1 çekirdek | 2 çekirdek (AES-NI VPN için) | 1 vCPU'da **~150-160 Mbit/s stateful forwarding, %99-100 CPU**; yük testi 3600 sn çökme yok |
| RAM | 1 GB | 2 GB (IDS/Suricata için 4 GB) | yük altında **350-550 MB** kullanım; 1 GB ile OOM/swap yok |
| Disk | 8 GB | 16-32 GB SSD | OPNsense kurulumu ~1,5-2 GB + loglar; Alpine RAM-live 37 MB |
| NIC | 2× Gigabit (WAN+LAN) | 3× Gigabit (DMZ) | em/e1000 ve Intel çipli NIC önerisi; USB NIC'ler yük altında riskli |
| Güç | ≤25 W | ≤15 W (pasif soğutma) | thin client ölçümleri: T620 Plus idle 5-6 W, max 10-11 W |
| Port | 2 | 3 | WAN/LAN/DMZ; VLAN ile 2 porta inilebilir (yönetilen switch gerekir) |

## Ölçüm özeti (VM, 2026-12-15/16)

| Metrik | Ölçülen |
|---|---|
| Stateful throughput (tek akış) | 159 Mbit/s (%99 CPU) |
| 4 paralel akış (3600 sn) | çökme yok; CPU %100, RAM 350-550 MB, state maks 343 |
| Kurulum + konfigürasyon | OPNsense UFS, 1 GB RAM ile kuruldu (kurulum uyarısına rağmen) |
| Servisler | SSH, HTTPS GUI, DNS, DHCP, DNAT, rate-limit |
| Kararlılık | 1 saat + 7 senaryo + reboot: tümü PASS |

## Donanım seçim kriterleri (sıralı)

1. **x86-64 mimari** (OPNsense/FreeBSD uyumu) — ARM seçilirse geçişli destek gerekir.
2. **En az 2 Ethernet portu** (3. port DMZ için; yoksa VLAN/managed switch).
3. **AES-NI** (WireGuard/IPsec planlanıyorsa; HP T620 Plus GX-420CA destekler).
4. **Pasif soğutma / ≤15 W** (7/24 çalışma için enerji maliyeti, bkz. energy_cost_model.md).
5. **Ikinci el bulunabilirlik ve fiyat** (thin client pazarı likit: 2.500-2.650 TL).
6. **M.2/SATA slotu** (SSD için; CF/hafıza kartı yerine SSD dayanıklılığı).
7. **SoC yerine standart PCIe** (NIC takılabilmesi) — t620 **Plus** bunu sağlar.
