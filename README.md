# taptype — terminal

minimal, beautiful monkeytype for your terminal.  
**sadece küçük harf • ingilizce • 30s / 50s • düşük gecikmeli daktilo sesi • hatasız akış**

> site gibi hissettirir, terminalde çalışır. `venv` ile kur, `rm -rf venv` ile tertemiz sil. sistem pip'ini kirletmez.

```
 taptype
  [ 30s ]  50s  •  english  •  ♪ on
 ────────────────────────────────────
   breeze  canvas  whisper  harbor  summit  cascade  meadow  horizon
   lantern  journey  anchor  crystal  forest  orbit  prairie  thunder
   vintage  wander  humble  gentle  beyond  ceramic ...

   type to start • focus • breathe

   tab + enter — restart  •  ctrl+backspace — clear word  •  m — sound  •  Q — quit
```

---

## ✨ özellikler

- **birebir monkeytype mantığı** — yanlış harf anında kırmızı, doğru beyaz, yazılmamış gri; fazla harf koyu kırmızı
- **geri alma** sitedeki gibi katı: `space` ile geçtiğin kelimeye geri dönemezsin, sadece içinde olduğun kelimeyi silebilirsin — hız disiplini için
- **ctrl + backspace** kelimeyi anında temizler
- **canlı sayaç** — üstte `time` + `wpm` + `acc` her saniye güncellenir, yanıp sönen sarı imleç `▏`
- **30s ve 50s modları** — `1` / `2` ile anında değişir, `tab` / `enter` / `esc` ile reset
- **~1055 kelimelik havuz** — monkeytype `english_1k` tabanlı, küçük harfe normalize, tekrar önleyici (son 8'de aynı kelime gelmez) — 200 kelime yetmezdi, bu yeterli
- **düşük gecikmeli daktilo sesi** — macOS'ta `AudioToolbox` (`AudioServicesPlaySystemSound` via `ctypes`) ile anında, gecikmesiz; Linux `paplay`/`aplay` kuyruklu, Windows `winsound`. `m` ile aç/kapat. ses dosyası ilk çalışmada 7ms crisp click olarak sentezlenir, `q` input'tur `Q` (shift+q) çıkış — artık çakışma yok
- **gerçek wpm grafiği** — dandik değil: `█ ▇ ▆ ▅` bloklar, `raw` için `░` gölge, doğru oranlanmış eksenler, sonuç ekranında ortalanmış
- **sonuç ekranı** — `wpm / raw / acc / chars (correct/incorrect/extra/missed) / time` + grafik
- **responsive** — 50×16'dan 200×60'a kadar, ortalanmış, 256-renk optimize (bg #323437, sub #646669, main #d1d0c5, caret #e2b714, error #ca4754)
- **ürün iskeleti** — `taptype`, `tt` komutları, `venv` first, tek komut kur, tek komut sil

---

## 🚀 kurulum

### gereksinim
- python 3.8+
- macOS / linux terminal (iterm2, kitty, gnome-terminal, alacritty)
- windows: `pip install windows-curses`

### önerilen — venv ile (temiz)

```bash
git clone https://github.com/you/taptype.git
cd taptype

python3 -m venv venv
source venv/bin/activate          # windows: venv\Scripts\activate

pip install -r requirements.txt   # sıfır bağımlılık, uyumluluk için
pip install -e .                  # düzenle, anında yansır

taptype
# alias:
tt
python -m taptype
# venv'siz:
./run.sh
./venv/bin/taptype
```

> `venv/` `.gitignore`'da — repo'ya girmez. `--break-system-packages` gerekmez.

### alternatif — pipx

```bash
pipx install .
taptype
```

### çalıştır

```bash
taptype
tt
python -m taptype
```

---

## 🗑️ kaldırma — tertemiz

```bash
# venv ile kurduysan:
deactivate 2>/dev/null; rm -rf venv
rm -rf ~/.cache/taptype
rm -f /tmp/taptype_click.wav
rm -f assets/click.wav

# pip/pipx ile kurduysan:
pip uninstall taptype -y
pipx uninstall taptype
```

---

## 🎮 kullanım

| tuş | iş |
|-----|-----|
| yaz | sayaç ilk harfte başlar |
| `space` | kelimeyi bitir, sonrakine geç (yanlış da olsa geçer) |
| `backspace` | sadece içindeki kelimeyi siler |
| `ctrl + backspace` / `ctrl + w` | kelimeyi komple siler |
| `tab` veya `enter` | yeniden başlat |
| `esc` | reset |
| `1` | 30s modu |
| `2` | 50s modu |
| `m` | daktilo sesi aç/kapat |
| `Q` (büyük Q) | çık — `q` küçük harf her zaman yazılır, çakışma yok |
| `ctrl + c` | çık |

**hesaplama:** `wpm = (doğru karakter + doğru space)/5/dk` • `raw = tüm tuş/5/dk` • `acc = doğru/toplam*100`

---

## 🎨 tasarım notları

- **minimal** — noktalama/büyük harf/sayı yok, sadece `a-z` + `space`
- **imleç** — `0.53s` blink, sarı underline
- **grafik** — `52×7`, `█` dolu `░` raw, max/mid/0 etiketli
- **ses** — 7ms 1450Hz + 2750Hz, `exp(-t*520)` zarf, macOS'ta `AudioServicesPlaySystemSound` ile ~2ms gecikme (eski `afplay` spawn ~120ms gecikmeli/bozuktu, düzeltildi), Linux kuyruklu worker ile pile-up yok

---

## 📦 yapı

```
taptype/
├── pyproject.toml          # name=taptype, scripts: taptype, tt
├── README.md
├── LICENSE (MIT)
├── requirements.txt        # sıfır runtime deps
├── Makefile                # make venv / run / clean / uninstall
├── run.sh                  # ./run.sh — venv auto-setup
├── assets/                 # click.wav sentezlenir (gitignore)
└── taptype/
    ├── __init__.py
    ├── __main__.py         # python -m taptype
    ├── app.py              # curses engine + stats + graph
    ├── words.py            # 1055 kelime + generate_sequence()
    ├── sound.py            # AudioToolbox/low-latency + queued fallback
    └── theme.py            # palette + curses pairs
```

---

## 🔧 sorun giderme

**ses yok** → `m` ile aç, `afplay assets/click.wav` dene (macOS). linux'ta `paplay` kurulu mu? ses artık gecikmesiz — eski sürümde `afplay` spawn gecikmeli/bozuktu, `sound.py` yenilendi.

**q yazılmıyor** → artık `q` her zaman yazılır, çıkış için `Q` (shift+q) kullan.

**renk soluk** → `echo $TERM` → `xterm-256color` olmalı.

**terminal küçük** → 50×16 büyüt, `Q` ile çık.

**windows** → `pip install windows-curses`.

---

## 🛣️ yol haritası

- [ ] `words 50/100` modu
- [ ] quote modu
- [ ] `~/.cache/taptype/history.json` + pb
- [ ] tema seçici

---

## 📜 lisans

MIT — istediğin gibi kullan. çatalarsan adını koru.

---

<p align="center"><sub>taptype 1.0.0 • terminal first • monkeytype-inspired • made with focus</sub></p>
