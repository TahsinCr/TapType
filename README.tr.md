<p align="right">
  <a href="README.md">English</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="docs/hero.svg" alt="taptype" width="760" />
</p>

<p align="center">
  Terminaliniz için minimal, Monkeytype esintili yazma hızı testi.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8%2B-323437?style=flat-square&labelColor=232528&color=e2b714" alt="Python 3.8+" />
  <img src="https://img.shields.io/badge/lisans-MIT-323437?style=flat-square&labelColor=232528&color=45474b" alt="MIT Lisansı" />
  <img src="https://img.shields.io/badge/modlar-english%20%C2%B7%20code-323437?style=flat-square&labelColor=232528&color=45474b" alt="Modlar: english ve code" />
  <img src="https://img.shields.io/badge/platform-macOS%20%C2%B7%20Linux%20%C2%B7%20Windows-323437?style=flat-square&labelColor=232528&color=45474b" alt="macOS, Linux, Windows" />
</p>

<br />

<p align="center">
  <img src="docs/screenshots/typing.png" alt="taptype yazma ekranı" width="49%" />
  <img src="docs/screenshots/results.png" alt="taptype sonuçlar ve WPM geçmiş grafiği" width="49%" />
</p>
<p align="center">
  <sub>Canlı yazma ekranı ve sabit altın imleç &nbsp;·&nbsp; Sonuç özeti ve ölçekli WPM geçmiş grafiği</sub>
</p>

---

## Öne Çıkanlar

- **Birebir Monkeytype motoru** — yazılmamış kelimeler soluk gri, doğru karakterler parlak beyaz, hatalar mercan kırmızısı, fazla karakterler koyu kırmızı; yanıp sönmeyen sabit altın imleç ve yalnızca aktif kelimeyi düzenleyen katı `Backspace` (`Ctrl+Backspace` / `Ctrl+W` aktif kelimeyi tamamen temizler).
- **2 seviyeli mod sistemi** — `english` (`standard` 200 kelimelik akış, `5k` 5.186 kelimelik havuz) ile `code` (15 dilin tamamı için `all` veya her dil için derinleştirilmiş alt modlar) arasında akıcı geçiş.
- **Serika Dark 256-renk arayüzü** — ferah satır aralığı ve taşma olmadan `50×16` kadar küçük terminallere bile uyum sağlayan kompakt etiketler (`eng·std`, `code·py`, `code·rn`).
- **NK Cream mekanik switch sesi** — gerçek MIT lisanslı kayıtlar (`assets/sounds/`); `space`, `backspace`, `enter` ve art arda tekrarsız 5 tuş varyantı RAM'den mikslenir (macOS'ta `AudioQueue`, Linux'ta `libpulse-simple` / CLI yedeği, Windows'ta `winsound`).
- **Sıfır gereksiz bağımlılık** — macOS ve Linux'ta saf Python 3.8+ standart kütüphanesi (Windows'ta `windows-curses` otomatik kurulur).

---

## Modlar ve Alt Modlar

`taptype`, kelime havuzlarını **Ana Modlar** (`english`, `code`) ve **Alt Modlar** şeklinde iki katmanda düzenler. Üst çubukta ve sonuç ekranında ana mod ile alt mod daima birlikte gösterilir; ayrıca her ana mod son seçili alt modunu hatırlar.

| Ana Mod | Alt Mod | Dar Görünüm | Havuz | Açıklama | CLI Bayrağı |
|---|---|---|---:|---|---|
| `english` | `standard` | `eng·std` | 200 | Sık kullanılan İngilizce kelimeler (varsayılan) | `--mode english:standard` |
| `english` | `5k` | `eng·5k` | 5.186 | Genişletilmiş küçük harf İngilizce sözlük | `--mode english:5k` |
| `code` | `all` | `code·all` | 581 | 15 programlama dilinden çekirdek terimler | `--mode code` |
| `code` | `<lang>` | `code·<id>` | 99–140 | Dile özel kapsamlı sözlük (çekirdek + genişletilmiş) | `--mode code:<lang>` |

<details>
<summary><strong>15 programlama dili alt modunun tamamı</strong> (tamamı küçük harf ASCII <code>a–z</code>, dil başına 99–140 terim)</summary>

| Dil | Alt Mod ID | Dar Görünüm | Çekirdek | Genişletilmiş | Toplam | CLI Örneği |
|---|---|---|---:|---:|---:|---|
| Python | `python` | `code·py` | 76 | 63 | 139 | `--mode code:python` |
| JavaScript | `javascript` | `code·js` | 67 | 61 | 128 | `--mode code:javascript` |
| TypeScript | `typescript` | `code·ts` | 50 | 49 | 99 | `--mode code:typescript` |
| C++ | `cpp` | `code·c++` | 64 | 54 | 118 | `--mode code:cpp` |
| C | `c` | `code·c` | 60 | 65 | 125 | `--mode code:c` |
| C# | `csharp` | `code·c#` | 64 | 56 | 120 | `--mode code:csharp` |
| Java | `java` | `code·java` | 65 | 56 | 121 | `--mode code:java` |
| Swift | `swift` | `code·swift` | 73 | 53 | 126 | `--mode code:swift` |
| Kotlin | `kotlin` | `code·kt` | 76 | 58 | 134 | `--mode code:kotlin` |
| React Native | `react_native` | `code·rn` | 52 | 53 | 105 | `--mode code:react_native` |
| HTML | `html` | `code·html` | 62 | 63 | 125 | `--mode code:html` |
| CSS | `css` | `code·css` | 74 | 66 | 140 | `--mode code:css` |
| Go | `go` | `code·go` | 57 | 56 | 113 | `--mode code:go` |
| Rust | `rust` | `code·rs` | 71 | 60 | 131 | `--mode code:rust` |
| SQL | `sql` | `code·sql` | 70 | 69 | 139 | `--mode code:sql` |

> CLI'da desteklenen kısayol adları: `c++` → `cpp`, `c#` → `csharp`, `react-native` → `react_native` ve eski mod adları `normal` → `english:standard`, `english5k` → `english:5k`.

</details>

---

## Hızlı Başlangıç

**Python 3.8+** ve 256 renk destekli bir terminal (`xterm-256color`, iTerm2, Kitty, Alacritty veya Windows Terminal) gerektirir.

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

### Windows

<details>
<summary>PowerShell ve Komut İstemi (CMD)</summary>

**PowerShell:**

```powershell
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\Activate.ps1
pip install .
python main.py
```

**Komut İstemi (CMD):**

```cmd
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\activate.bat
pip install .
python main.py
```

> `pip install .` Windows'ta `windows-curses` paketini otomatik kurar; macOS ve Linux'ta harici paket gerektirmez.

</details>

### CLI Kullanımı

```bash
python main.py                     # 30s, english · standard (varsayılan)
python -m taptype                  # Python modülü olarak çalıştır
python main.py --mode english:5k   # 5.186 kelimelik İngilizce havuz
python main.py --mode code         # code · all (581 çekirdek terim)
python main.py --mode code:python  # tek parametrede mod:altmod seçimi
python main.py -m code -s swift    # ayrı --mode ve --submode bayrakları
python main.py --help              # seçenekleri ve kısayolları göster
python main.py --version           # sürümü yazdır
```

---

## Kısayollar

| Tuş | İşlev |
|---|---|
| `a`–`z` | İlk tuş vuruşunda sayacı başlat ve yaz |
| <kbd>Space</kbd> | Aktif kelimeyi tamamla ve sonrakine geç |
| <kbd>Backspace</kbd> | Aktif kelimedeki son karakteri sil |
| <kbd>Ctrl</kbd>+<kbd>Backspace</kbd> / <kbd>Ctrl</kbd>+<kbd>W</kbd> | Aktif kelimeyi tamamen temizle |
| <kbd>Tab</kbd> | Testi yeniden başlat (<kbd>Esc</kbd> sıfırlar; sonuç ekranında <kbd>Enter</kbd> / <kbd>R</kbd> de çalışır) |
| <kbd>1</kbd> / <kbd>2</kbd> | Test süresini değiştir (`30s` / `50s`) |
| <kbd>C</kbd> / <kbd>Shift</kbd>+<kbd>Tab</kbd> | Ana modu değiştir (`english` ↔ `code`; sonuç ekranında `c` de çalışır) |
| <kbd>←</kbd> / <kbd>→</kbd> / <kbd>S</kbd> | Önceki / sonraki alt moda geç (sonuç ekranında `s` de çalışır) |
| <kbd>M</kbd> | NK Cream sesini aç/kapat (`m` test sırasında harf olarak yazılır; sonuç ekranında çalışır) |
| <kbd>Q</kbd> / <kbd>Ctrl</kbd>+<kbd>C</kbd> | Çıkış (`q` her zaman harf olarak yazılır) |

> **Yazma koruması:** Tek tuşlu kısayollar (`1`, `2`, `C`, `S`, `M`, `Q`) büyük harf veya kelime dışı tuşlar kullanır ve karakter aktif hedef kelimenin parçası olduğunda kısayol yerine yazmaya öncelik verir.

### Puanlama

- **WPM** — `(doğru_harf + doğru_boşluk) / 5 / dakika`
- **Raw WPM** — `ham_karakter / 5 / dakika` *(doğru, hatalı, fazla, eksik ve boşluklar dahil)*
- **Doğruluk (Acc)** — `doğru_harf / toplam_yazılan_harf * 100`

---

## Mimari ve Mod Genişletme

```text
taptype/
├── .github/workflows/ci.yml   # Çoklu platform CI (Linux, macOS, Windows)
├── assets/sounds/             # NK Cream mekanik switch WAV dosyaları + LICENSE
├── docs/
│   ├── hero.svg               # Minimal Serika Dark README başlık görseli
│   └── screenshots/           # Yazma ve sonuç ekran görüntüleri
├── taptype/
│   ├── __init__.py            # Paket sürümü
│   ├── __main__.py            # python -m taptype giriş noktası
│   ├── app.py                 # Curses arayüzü, CLI, olay döngüsü, WPM grafiği
│   ├── code_words.py          # 15 dil için çekirdek ve genişletilmiş kod havuzları
│   ├── engine.py              # TypingSession, satır sarma, puanlama, mod belleği
│   ├── modes.py               # 2 seviyeli TypingMode / SubMode kaydı ve ayrıştırıcısı
│   ├── sound.py               # Polifonik RAM mikseri ve platform ses sürücüleri
│   ├── theme.py               # Serika Dark 256-renk paleti ve curses renk çiftleri
│   └── words.py               # 200 ve 5.186 kelimelik İngilizce havuz + dizi üretici
├── tests/                     # Birim ve CLI test paketi
├── Makefile                   # venv, dev, test, lint, typecheck, check, clean
├── main.py                    # Giriş noktası (python main.py)
└── pyproject.toml             # Paket metaverisi ve araç yapılandırması
```

Tüm modlar, üst çubuk etiketleri, klavye kısayolları ve CLI doğrulaması [`taptype/modes.py`](taptype/modes.py) içindeki `MODES` kaydından beslenir. Yeni bir mod veya alt mod eklemek için yalnızca yeni bir `SubMode` ya da `TypingMode` eklemeniz yeterlidir:

```python
SubMode(
    id="vim",
    label="vim",
    short_label="vim",
    description="Common Vim motions and commands",
    words=("normal", "visual", "buffer", "register", "macro"),
)
```

---

## Geliştirme

```bash
make dev                                 # pytest, ruff ve mypy ile düzenlenebilir kurulum
make test                                # pytest çalıştır
python -m unittest discover -s tests -v  # stdlib unittest paketini çalıştır
make lint                                # ruff çalıştır
make typecheck                           # mypy çalıştır
make check                               # sözdizimi kontrolü + pytest
make clean                               # önbellek ve derleme artıklarını temizle
```

---

## Sorun Giderme

- **Ses yok** — Sesi açmak için <kbd>M</kbd> tuşuna basın. Linux'ta `libpulse` (`paplay` / `pw-play`) veya `aplay` kurulu olduğundan emin olun.
- **Küçük `q`, `m`, `c` veya `s` kısayol tetiklemiyor** — Tasarım gereği küçük harfler doğrudan kelime içine yazılır; <kbd>Shift</kbd> (`Q`, `M`, `C`, `S`), <kbd>Shift</kbd>+<kbd>Tab</kbd> veya <kbd>←</kbd> / <kbd>→</kbd> kullanın.
- **Renkler soluk** — `echo $TERM` çıktısının `xterm-256color` gibi 256 renk destekli bir terminal olduğunu doğrulayın.
- **Terminal çok küçük** — Pencereyi en az `50×16` boyutuna büyütün veya <kbd>Q</kbd> ile çıkın.

---

## Kaldırma

```bash
make uninstall
# veya:
pip uninstall taptype -y
```

---

## Lisans ve Atıf

- **Kod** — [MIT Lisansı](LICENSE)
- **Ses kayıtları** — [`assets/sounds/`](assets/sounds/LICENSE) içindeki NK Cream mekanik switch kayıtları (MIT Lisansı)
