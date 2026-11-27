<p align="right">
  <a href="README.md">English</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a>
</p>

# taptype

Terminaliniz için minimal, Monkeytype esintili yazma hızı testi.  
**Küçük harf İngilizce • 30s / 50s modları • NK Cream mekanik klavye sesi • Çoklu platform**

<p align="center">
  <img src="docs/screenshots/typing.png" alt="taptype yazma ekranı" width="760" />
</p>

<p align="center">
  <img src="docs/screenshots/results.png" alt="taptype sonuçlar ve WPM geçmiş grafiği" width="760" />
</p>

---

## Özellikler

- **Birebir Monkeytype geri bildirimi** — yazılmamış kelimeler soluk gri, doğru harfler parlak beyaz, hatalar mercan kırmızısı, fazla harfler koyu kırmızı; aktif harfte yanıp sönmeyen sabit altın vurgu.
- **Serika Dark 256-renk paleti** — sıcak altın sayaç, yüksek kontrast ve hem küçük (`50×16`) hem geniş terminallere uyum sağlayan ferah satır aralığı.
- **Katı kelime düzeyi silme** — `Space` ile sonraki kelimeye geçilir ve önceki kelimeler kilitlenir; `Backspace` yalnızca aktif kelimeyi düzenler (`Ctrl+Backspace` / `Ctrl+W` aktif kelimeyi temizler).
- **5.186 kelimelik havuz** — yakın tekrar önleme pencereli küçük harf İngilizce kelime listesi.
- **NK Cream mekanik klavye sesi** — gerçek NK Cream kayıtları (MIT lisanslı, `assets/sounds/`); `space`, `backspace`, `enter` ve art arda tekrarsız 5 tuş varyantı ile RAM üzerinden çalınır (macOS'ta otomatik boşta-duraklatmalı CoreAudio `AudioQueue`, Linux'ta `libpulse-simple` / CLI yedeği, Windows'ta `winsound` `SND_MEMORY`). `M` (`Shift+M`) ile açılıp kapatılır.
- **Canlı sayaç ve sonuç grafiği** — yazarken anlık süre, WPM ve doğruluk; bitişte `wpm / raw / acc / chars / time` özeti ve ölçekli `█ / ░` WPM geçmiş grafiği.
- **Sıfır gereksiz bağımlılık** — macOS ve Linux'ta yalnızca Python standart kütüphanesi (Windows'ta `windows-curses` otomatik kurulur).

---

## Kurulum

### Gereksinimler

- Python 3.8+
- 256 renk destekli macOS, Linux veya Windows terminali (`xterm-256color`, iTerm2, Kitty, Alacritty, Windows Terminal)

### macOS / Linux

```bash
git clone https://github.com/taptype/taptype.git
cd taptype

python3 -m venv venv
source venv/bin/activate
pip install .
python main.py
```

Veya `make` ile:

```bash
make venv
source venv/bin/activate
python main.py
```

### Windows (PowerShell)

```powershell
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\Activate.ps1
pip install .
python main.py
```

### Windows (Komut İstemi / CMD)

```cmd
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\activate.bat
pip install .
python main.py
```

> `pip install .` Windows'ta `windows-curses` paketini otomatik kurar; macOS ve Linux'ta hiçbir harici bağımlılık gerektirmez.

---

## Kullanım

```bash
python main.py             # yazma testini başlat (30s modu)
python -m taptype          # modül olarak çalıştır
python main.py --help      # CLI yardımını göster
python main.py --version   # sürümü göster
```

### Kısayollar

| Tuş | İşlev |
|-----|-------|
| `a–z` | İlk tuşta sayacı başlat ve yaz |
| `Space` | Aktif kelimeyi tamamla ve sonrakine geç |
| `Backspace` | Aktif kelimedeki son harfi sil |
| `Ctrl+Backspace` / `Ctrl+W` | Aktif kelimeyi tamamen temizle |
| `Tab` | Testi yeniden başlat |
| `Esc` | Testi sıfırla |
| `1` | 30s moduna geç |
| `2` | 50s moduna geç |
| `M` (`Shift+M`) | Sesi aç/kapat (`m` yazı girişi olarak yazılır; sonuç ekranında `m`/`M` çalışır) |
| `Q` (`Shift+Q`) | Çıkış (`q` her zaman yazı girişi olarak yazılır) |
| `Ctrl+C` | Çıkış |

### Puanlama

- **WPM**: `(doğru_harf + doğru_boşluk) / 5 / dakika`
- **Raw WPM**: `toplam_tuş_vuruşu / 5 / dakika`
- **Doğruluk (Acc)**: `doğru_harf / toplam_yazılan_harf * 100`

---

## Proje Yapısı

```text
taptype/
├── .github/workflows/ci.yml   # Çoklu platform CI (Linux, macOS, Windows)
├── docs/screenshots/          # README ekran görüntüleri
├── assets/sounds/             # NK Cream mekanik switch WAV dosyaları + LICENSE
├── main.py                    # Giriş noktası (python main.py)
├── pyproject.toml             # Paket metaverisi, varlıklar ve araç ayarları
├── requirements.txt           # Platform bağımlılık notu (win32 için windows-curses)
├── Makefile                   # venv, run, test, lint, typecheck, clean, uninstall
├── LICENSE                    # MIT
├── tests/                     # Birim test paketi
└── taptype/
    ├── __init__.py            # Paket sürümü
    ├── __main__.py            # python -m taptype giriş noktası
    ├── app.py                 # Curses arayüzü, olay döngüsü, istatistik, WPM grafiği
    ├── engine.py              # Saf yazma oturumu durumu, satır sarma, istatistikler
    ├── words.py               # 5.186 kelimelik havuz ve dizi üretici
    ├── sound.py               # Polifonik RAM mikseri + platform ses sürücüleri
    └── theme.py               # Serika Dark 256-renk paleti ve curses renk çiftleri
```

---

## Geliştirme

```bash
make dev                                       # pytest, ruff, mypy ile düzenlenebilir kurulum
make test                                      # pytest çalıştır
python -m unittest discover -s tests -v        # standart unittest paketini çalıştır
make lint                                      # ruff çalıştır
make typecheck                                 # mypy çalıştır
make check                                     # sözdizimi kontrolü + pytest
make clean                                     # önbellek ve derleme artıklarını temizle
```

---

## Sorun Giderme

- **Ses yok**: Sesi açmak için `M` (`Shift+M`) tuşuna basın. Linux'ta `libpulse` (`paplay` / `pw-play`) veya `aplay` kurulu olduğundan emin olun.
- **`q` veya `m` çıkış/sessiz yapmıyor**: Tasarım gereği küçük `q` ve `m` kelime içine yazılır; çıkış için `Q` (`Shift+Q`), ses için `M` (`Shift+M`) kullanın.
- **Renkler soluk**: `echo $TERM` çıktısının `xterm-256color` gibi 256 renk destekli bir terminal olduğunu doğrulayın.
- **Terminal çok küçük**: Pencereyi en az `50×16` boyutuna büyütün veya `Q` ile çıkın.

---

## Kaldırma

```bash
make uninstall
# veya:
pip uninstall taptype -y
```

---

## Lisans ve Atıf

- Kod: [MIT Lisansı](LICENSE)
- Ses örnekleri: [`assets/sounds/`](assets/sounds/LICENSE) içindeki NK Cream mekanik switch kayıtları (MIT Lisansı)
