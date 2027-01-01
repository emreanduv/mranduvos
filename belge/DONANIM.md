# Donanım listesi

Denenen her bilgisayar bir satırdır. Yalnız gerçekten görülen sonuç yazılır; denenmeyen **"denenmedi"** olarak kalır, "çalışır" sayılmaz. Seri numarası, kullanıcı adı ve ağ bilgisi yazılmaz.

| Bilgisayar | Sürüm, tarih | Ekran kartı | Ses | Wi-Fi | Uyku | Yazıcı |
|---|---|---|---|---|---|---|
| Dell Precision T7810 (iki Xeon E5-2630 v3, 16 GB, SATA disk) | 2026.12.30-127, 31 Aralık 2026, XFCE (X11) | ✅ RX 580 (`amdgpu`): OpenGL 4.6, Vulkan (Mesa 25.0.7); çizimi bu kart yapıyor. ⚠️ İkinci kart Quadro K620 `nouveau` ile tanınıyor; NVIDIA'nın kendi sürücüsü denenmedi | 🔄 Dahili ses ve RX 580'in HDMI sesi tanındı, HDMI seçili; kulakla dinleme ve mikrofon denenmedi | Kart yok, denenmedi. Kablolu ağ ✅ Intel I217-LM (`e1000e`) | Denenmedi (derin uyku destekli görünüyor) | Denenmedi: yazıcı bağlı değil. CUPS çalışıyor |

Bluetooth, parmak izi, kamera ve dizüstü pili bu makinede yok; hiçbiri denenmedi.

## Yeni satır eklemek
1. Karşılama → Başla → Sorun raporu: ekran kartı ve sürücü adları oradan alınır. Raporun kendisi buraya konmaz.
2. Ses: bir video aç, hoparlörden ve kulaklıktan dinle; mikrofonla kısa kayıt al.
3. Wi-Fi: bağlan, uykudan sonra kendiliğinden bağlandığına bak.
4. Uyku: açık işleri kaydet, beş dakika uyut, uyandır; ekran, ses ve ağ geri geldi mi bak.
5. Yazıcı: takınca kendiliğinden göründü mü, deneme sayfası çıktı mı bak.

İşaretler: ✅ denendi, çalışıyor · ⚠️ çalışıyor, sınırı var · ❌ çalışmıyor · 🔄 yarısı denendi.
