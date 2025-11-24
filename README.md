# WT-MTS Masaüstü Uygulaması

Antigravity/PySide6 temelli Web Tasarım Müşteri Takip Sistemi. Temel özellikler:

- Müşteri kayıtlarını CRUD ile yönetme
- Son 30 güne ait aktivite logları
- 15 gün kala yenileme hatırlatma pop-up + snooze
- Dashboard'da toplam müşteri, durum dağılımı ve yaklaşan yenilemeler

## Kurulum

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

İlk açılışta `data/customers.json` boş ise örnek üç kayıt otomatik eklenir. Hatırlatma sesi eklemek için `utils/settings.py` içindeki `reminder_sound` alanına yerel bir `.wav` dosyasının yolunu verin.


