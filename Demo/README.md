# Demo Videosu (sessiz)

- Dosya: `demo.mp4`
- Süre: 201,6 saniye (3 dk 22 sn)
- Biçim: H.264, 1920×1080, 15 fps, **ses yok**
- Boyut: ~1,8 MB
- Başlık: `KalkanFW Demo`

## Video akışı

1. PowerShell terminali ve komutların harf harf yazılışı
2. OPNsense etkin kural özeti: DNAT `WAN:8080 → DMZ:80`, DMZ→LAN blok kuralı
3. **T1 (canlı):** Kali'den `nmap -Pn -sS -p 22,80,443,3389 192.168.10.10` → 4/4 `filtered`
4. **T2 (canlı):** Kali'den `curl http://192.168.5.128:8080/` → “DMZ web test”, HTTP 200; WAN taramasında yalnız 8080 açık
5. **T4 (canlı):** Alpine-DMZ konsolundan LAN'a `ping -c 2 192.168.10.10` → %100 kayıp; OPNsense filtre logunda `em2,match,block` kayıtları
6. T5 kanıtı (filtre logunda 12 `em0,match,block` satırı) ve T6 hız limiti/karantina özeti
7. 1 saatlik yük testi özeti (3600 sn, çökme yok; CPU/RAM/state, HTTP ve WAN kontrolleri)
8. Enerji/maliyet modeli (HP T620 Plus, HP T620, Intel N100 ve eski masaüstü karşılaştırması)

Demo, canlı laboratuvar ortamında (OPNsense 26.7 + Kali + Alpine-DMZ) terminal üzerinden alınmış sessiz bir ekran kaydıdır.
