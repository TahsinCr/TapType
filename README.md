# typing monkey — terminal

minimal, beautiful monkeytype for your terminal.  
**sadece küçük harf • ingilizce • 30s / 50s • daktilo sesi • hatasız akış**

> site gibi hissettirir, terminalde çalışır. `pip install` ile tek komut, `pip uninstall` ile tertemiz silinir. çöp bırakmaz.

```
 typing monkey
  [ 30s ]  50s  •  english  •  ♪ on
 ────────────────────────────────────
   breeze  canvas  whisper  harbor  summit  cascade  meadow  horizon
   lantern  journey  anchor  crystal  forest  orbit  prairie  thunder
   vintage  wander  humble  gentle  beyond  ceramic ...

   type to start • focus • breathe

   tab + enter — restart  •  ctrl+backspace — clear word  •  m — sound
```

---

## ✨ özellikler

- **birebir monkeytype mantığı** — yanlış harf anında kırmızı, doğru beyaz, yazılmamış gri; fazla harf koyu kırmızı
- **geri alma** sitedeki gibi katı: `space` ile geçtiğin kelimeye geri dönemezsin, sadece içinde olduğun kelimeyi silebilirsin — hız disiplini için
- **ctrl + backspace** kelimeyi anında temizler
- **canlı sayaç** — üstte `time` + `wpm` + `acc` her saniye güncellenir, yanıp sönen sarı imleç `▏`
- **30s ve 50s modları** — `1` / `2` ile anında değişir, `tab` / `enter` / `esc` ile reset
- **~1055 kelimelik havuz** — monkeytype `english_1k` tabanlı, küçük harfe normalize edildi, tekrar önleyici karıştırma (son 8 içinde aynı kelime gelmez)
- **daktilo sesi** — her tuşta mekanik `click`, hatada tok ses. macOS `afplay`, Linux `paplay`/`aplay`, Windows `winsound`. `m` ile aç/kapat. ses dosyası ilk çalışmada sentezlenir, harici bağımlılık yok
- **gerçek wpm grafiği** — dandik değil: `█ ▇ ▆ ▅` bloklarla, `raw` için `░` gölge, doğru oranlanmış eksenler, sonuç ekranında ortalanmış
- **sonuç ekranı** — `wpm / raw / acc / chars (correct/incorrect/extra/missed) / time`, altında grafik
- **responsive** — 50×16'dan 200×60'a kadar temalı, ortalanmış layout, renkler 256-palete optimize (bg #323437, sub #646669, main #d1d0c5, caret #e2b714, error #ca4754)
- **tek dosya ruhu, ürün iskeleti** — `pip`/`pipx` ile kur, `typing-monkey`, `monkeytype`, `tm` komutlarından biri ile çalıştır

---

## 🚀 kurulum

### gereksinim
- python 3.8+ 
- macOS / linux terminal (iterm2, kitty, gnome-terminal, alacritty hepsi olur)  
- windows: `pip install windows-curses` gerekir (otomatik değilse manuel)

### önerilen — venv ile (temiz, sistem python'u kirletmez)

```bash
git clone https://github.com/you/typing-monkey.git
cd typing-monkey

python3 -m venv venv
source venv/bin/activate          # windows: venv\Scripts\activate

pip install -r requirements.txt   # sıfır bağımlılık, uyumluluk için
pip install -e .                  # geliştirme modu — düzenle, anında yansır

typing-monkey
# aliaslar da aynı:
monkeytype
tm
python -m typing_monkey
```

> `venv/` klasörü `.gitignore`'da — repo'ya girmez, silmesi tek komut. sistem `pip`'ine asla `--break-system-packages` gerekmez.

### alternatif — pipx (izole uygulama)

```bash
pipx install .
typing-monkey
```

### geliştirme modu (venv içinde)

```bash
source venv/bin/activate
pip install -e .
typing-monkey
```

### çalıştır (venv aktifken)

```bash
typing-monkey
monkeytype
tm
python -m typing_monkey
# venv dışındaysan:
./venv/bin/typing-monkey
```

---

## 🗑️ kaldırma — tertemiz

```bash
# venv ile kurduysan — tek komut, çöp yok:
deactivate 2>/dev/null; rm -rf venv
# cache temizle (isteğe bağlı)
rm -rf ~/.cache/typing-monkey
rm -f /tmp/typing_monkey_click.wav
rm -f assets/click.wav

# pip/pipx ile kurduysan:
pip uninstall typing-monkey -y
pipx uninstall typing-monkey
```

git repo'yu silmek istersen sadece klasörü sil — sistemde iz bırakmaz, global ayar yazmaz. `venv` zaten proje içinde izole.

---

## 🎮 kullanım

| tuş | iş |
|-----|-----|
| yaz | sayaç ilk harfte başlar |
| `space` | kelimeyi bitir, sonrakine geç (yanlış da olsa geçer, kırmızı kalır) |
| `backspace` | sadece içindeki kelimeyi siler |
| `ctrl + backspace` / `ctrl + w` | kelimeyi komple siler |
| `tab` veya `enter` | yeniden başlat |
| `esc` | reset |
| `1` | 30s modu |
| `2` | 50s modu |
| `m` | daktilo sesi aç/kapat |
| `ctrl + c` / `q` (sonuçta) | çık |

**hesaplama:**
- `wpm = (doğru karakter + doğru space) / 5 / dakika` — monkeytype formülü
- `raw = tüm tuşlar / 5 / dakika`
- `acc = doğru tuş / toplam tuş * 100`

---

## 🎨 tasarım notları

- **minimal** — noktalama, büyük harf, sayı yok. sadece `a-z` ve `space`
- **görsel hiyerarşi** — başlık dim, mod seçici sarı `REVERSE` ile vurgulu, kelimeler ortada 78 kolonla sınırlandırıldı, footer en altta dim
- **imleç** — `BLINK_INTERVAL 0.53s`, sarı underline, yazarken solid
- **grafik** — `GRAPH_W 52 × GRAPH_H 7`, üstte `max_wpm`, altta `0s—50s`, `█` dolu, `░` raw gölge. oranlı, yumuşak blok geçişli
- **ses** — 12ms'lik 1100Hz+2400Hz karışımı + noise, `exp(-t*380)` zarfı ile mekanik çıt. `subprocess.Popen` ile non-blocking

---

## 📦 proje yapısı

```
typing-monkey/
├── pyproject.toml          # pip metadata, console_scripts
├── README.md
├── LICENSE (MIT)
├── assets/                 # sentezlenen click.wav buraya düşer
└── typing_monkey/
    ├── __init__.py
    ├── __main__.py         # python -m typing_monkey
    ├── app.py              # curses engine + ui + stats + graph
    ├── words.py            # 1055 kelime + generate_sequence()
    ├── sound.py            # click sentezi + afplay/paplay/aplay
    └── theme.py            # palette + curses color pairs
```

---

## 🔧 sorun giderme

**ses gelmiyor** → `m` ile aç, terminalin sesi kısık olabilir, `afplay assets/click.wav` manuel dene. linux'ta `paplay` veya `aplay` kurulu mu kontrol et.

**renkler soluk** → terminalin 256-color desteklesin. `echo $TERM` → `xterm-256color` olmalı. iterm2/kitty'de varsayılan zaten.

**windows'ta hata** → `pip install windows-curses` sonra tekrar dene.

**terminal çok küçük uyarısı** → pencereyi 50×16 üstüne büyüt.

---

## 🛣️ yol haritası (isteğe bağlı)

- [ ] `words 50 / 100` modu (kelime bazlı)
- [ ] `quote` modu
- [ ] geçmiş kaydı `~/.cache/typing-monkey/history.json` + `pb` rozeti
- [ ] tema seçici (serika, vs code, oblivion)
- [ ] online leaderboard (gönüllü)

PR'lar açık — minimal ruhu bozmayacak eklemeler memnuniyetle.

---

## 📜 lisans

MIT — istediğin gibi kullan, sat, değiştir. tek ricamız: çatalarsan adını koru.

---

<p align="center"><sub>made with focus • terminal first • monkeytype-inspired • typing monkey 1.0.0</sub></p>
