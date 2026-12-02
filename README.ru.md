<p align="right">
  <a href="README.md">English</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="docs/hero.svg" alt="taptype" width="760" />
</p>

<p align="center">
  Минималистичный терминальный тренажёр печати в стиле Monkeytype.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8%2B-323437?style=flat-square&labelColor=232528&color=e2b714" alt="Python 3.8+" />
  <img src="https://img.shields.io/badge/license-MIT-323437?style=flat-square&labelColor=232528&color=45474b" alt="Лицензия MIT" />
  <img src="https://img.shields.io/badge/modes-english%20%C2%B7%20code-323437?style=flat-square&labelColor=232528&color=45474b" alt="Режимы: english и code" />
  <img src="https://img.shields.io/badge/platform-macOS%20%C2%B7%20Linux%20%C2%B7%20Windows-323437?style=flat-square&labelColor=232528&color=45474b" alt="macOS, Linux, Windows" />
</p>

<br />

<p align="center">
  <img src="docs/screenshots/typing.png" alt="taptype экран печати" width="49%" />
  <img src="docs/screenshots/results.png" alt="taptype результаты и график WPM" width="49%" />
</p>
<p align="center">
  <sub>Экран печати со стабильным золотым курсором &nbsp;·&nbsp; Итоги теста и масштабируемый график WPM</sub>
</p>

---

## Особенности

- **Точная механика Monkeytype** — ненабранные слова в приглушённом сером, верные символы ярко-белым, ошибки кораллово-красным, лишние символы тёмно-красным, немигающий золотой курсор и строгий `Backspace` в пределах активного слова (`Ctrl+Backspace` / `Ctrl+W` очищает слово целиком).
- **Двухуровневая система режимов** — мгновенное переключение между `english` (`standard` на 200 слов, `5k` на 5 186 слов) и `code` (`all` по всем 15 языкам или углублённая практика на конкретном языке).
- **Палитра Serika Dark (256 цветов)** — комфортный межстрочный интервал и компактные бейджи (`eng·std`, `code·py`, `code·rn`), аккуратно помещающиеся даже в терминалах `50×16` без переполнения.
- **Звук переключателей NK Cream** — реальные сэмплы под лицензией MIT (`assets/sounds/`): варианты для `space`, `backspace`, `enter` и 5 неповторяющихся вариантов для клавиш микшируются в RAM (`AudioQueue` на macOS, `libpulse-simple` / CLI на Linux, `winsound` на Windows).
- **Ноль лишних зависимостей** — только стандартная библиотека Python 3.8+ на macOS и Linux (`windows-curses` ставится автоматически на Windows).

---

## Режимы и подрежимы

В `taptype` словари организованы в два уровня: **основные режимы** (`english`, `code`) и **подрежимы**. Оба уровня всегда отображаются вместе в шапке и на экране результатов, а каждый основной режим запоминает свой последний выбранный подрежим.

| Основной режим | Подрежим | Компактно | Словарь | Описание | Флаг CLI |
|---|---|---|---:|---|---|
| `english` | `standard` | `eng·std` | 200 | Частотные английские слова (по умолчанию) | `--mode english:standard` |
| `english` | `5k` | `eng·5k` | 5 186 | Расширенный словарь строчных английских слов | `--mode english:5k` |
| `code` | `all` | `code·all` | 581 | Популярные базовые токены всех 15 языков | `--mode code` |
| `code` | `<lang>` | `code·<id>` | 99–140 | Углублённый словарь языка (базовый + расширенный) | `--mode code:<lang>` |

<details>
<summary><strong>Все 15 языковых подрежимов</strong> (строчный ASCII <code>a–z</code>, по 99–140 токенов в каждом)</summary>

| Язык | ID подрежима | Компактно | Базовый | Расширенный | Всего | Пример CLI |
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

> Поддерживаемые алиасы в CLI: `c++` → `cpp`, `c#` → `csharp`, `react-native` → `react_native`, а также устаревшие алиасы режимов `normal` → `english:standard` и `english5k` → `english:5k`.

</details>

---

## Быстрый старт

Требуется **Python 3.8+** и терминал с поддержкой 256 цветов (`xterm-256color`, iTerm2, Kitty, Alacritty или Windows Terminal).

### macOS / Linux

```bash
git clone https://github.com/taptype/taptype.git
cd taptype

python3 -m venv venv
source venv/bin/activate
pip install .
python main.py
```

Или через `make`:

```bash
make venv
source venv/bin/activate
python main.py
```

### Windows

<details>
<summary>PowerShell и Командная строка (CMD)</summary>

**PowerShell:**

```powershell
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\Activate.ps1
pip install .
python main.py
```

**Командная строка (CMD):**

```cmd
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\activate.bat
pip install .
python main.py
```

> `pip install .` автоматически устанавливает `windows-curses` на Windows и не требует внешних зависимостей на macOS и Linux.

</details>

### Использование CLI

```bash
python main.py                     # 30s, english · standard (по умолчанию)
python -m taptype                  # запуск как Python-модуль
python main.py --mode english:5k   # словарь английского на 5 186 слов
python main.py --mode code         # code · all (581 базовый токен)
python main.py --mode code:python  # указание режим:подрежим в одном флаге
python main.py -m code -s swift    # раздельные флаги --mode и --submode
python main.py --help              # справка по флагам и клавишам
python main.py --version           # версия программы
```

---

## Управление

| Клавиша | Действие |
|---|---|
| `a`–`z` | Старт таймера с первого нажатия и ввод символов |
| <kbd>Space</kbd> | Зафиксировать текущее слово и перейти к следующему |
| <kbd>Backspace</kbd> | Удалить символ в текущем слове |
| <kbd>Ctrl</kbd>+<kbd>Backspace</kbd> / <kbd>Ctrl</kbd>+<kbd>W</kbd> | Очистить текущее слово |
| <kbd>Tab</kbd> | Перезапустить тест (<kbd>Esc</kbd> сбрасывает; на экране итогов также работают <kbd>Enter</kbd> / <kbd>R</kbd>) |
| <kbd>1</kbd> / <kbd>2</kbd> | Выбрать длительность теста (`30s` / `50s`) |
| <kbd>C</kbd> / <kbd>Shift</kbd>+<kbd>Tab</kbd> | Переключить основной режим (`english` ↔ `code`; на итогах работает и `c`) |
| <kbd>←</kbd> / <kbd>→</kbd> / <kbd>S</kbd> | Переключить подрежим назад / вперёд (на итогах работает и `s`) |
| <kbd>M</kbd> | Вкл/выкл звук NK Cream (`m` вводится как буква во время теста; работает на итогах) |
| <kbd>Q</kbd> / <kbd>Ctrl</kbd>+<kbd>C</kbd> | Выход (`q` всегда вводится как буква) |

> **Защита ввода:** Одноклавишные шорткаты (`1`, `2`, `C`, `S`, `M`, `Q`) используют верхний регистр или несловесные клавиши и автоматически уступают место вводу, если символ входит в текущее целевое слово.

### Подсчёт результатов

- **WPM** — `(верные_символы + верные_пробелы) / 5 / минуты`
- **Raw WPM** — `все_символы / 5 / минуты` *(верные, ошибочные, лишние, пропущенные и пробелы)*
- **Точность (Acc)** — `верные_символы / всего_набрано_символов * 100`

---

## Архитектура и расширение режимов

```text
taptype/
├── .github/workflows/ci.yml   # Кроссплатформенный CI (Linux, macOS, Windows)
├── assets/sounds/             # WAV-сэмплы NK Cream + LICENSE
├── docs/
│   ├── hero.svg               # Минималистичный SVG-баннер в палитре Serika Dark
│   └── screenshots/           # Скриншоты экранов печати и результатов
├── taptype/
│   ├── __init__.py            # Версия пакета
│   ├── __main__.py            # Точка входа python -m taptype
│   ├── app.py                 # Curses UI, CLI, цикл событий, график WPM
│   ├── code_words.py          # Базовые и расширенные словари для 15 языков
│   ├── engine.py              # TypingSession, перенос строк, подсчёт, память режимов
│   ├── modes.py               # Двухуровневый реестр TypingMode / SubMode и парсер
│   ├── sound.py               # Полифонический RAM-микшер и аудио-бэкенды
│   ├── theme.py               # Палитра Serika Dark (256 цветов) и цветовые пары
│   └── words.py               # Словари на 200 и 5 186 английских слов + генератор
├── tests/                     # Модульные и CLI-тесты
├── Makefile                   # venv, dev, test, lint, typecheck, check, clean
├── main.py                    # Точка входа (python main.py)
└── pyproject.toml             # Метаданные пакета и настройки инструментов
```

Все режимы, бейджи в шапке, навигация клавишами и валидация CLI строятся из `MODES` в [`taptype/modes.py`](taptype/modes.py). Чтобы добавить новый режим или подрежим, достаточно зарегистрировать ещё один `SubMode` или `TypingMode`:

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

## Разработка

```bash
make dev                                 # установка в режиме редактирования с pytest, ruff, mypy
make test                                # запуск pytest
python -m unittest discover -s tests -v  # запуск тестов через unittest
make lint                                # проверка ruff
make typecheck                           # проверка типов mypy
make check                               # проверка компиляции + pytest
make clean                               # очистка кэшей и артефактов сборки
```

---

## Устранение неполадок

- **Нет звука** — Нажмите <kbd>M</kbd>, чтобы включить звук. На Linux убедитесь, что установлен `libpulse` (`paplay` / `pw-play`) или `aplay`.
- **Строчные `q`, `m`, `c` или `s` вводятся в текст вместо команды** — Так задумано: строчные буквы всегда печатаются в слово; используйте <kbd>Shift</kbd> (`Q`, `M`, `C`, `S`), <kbd>Shift</kbd>+<kbd>Tab</kbd> или <kbd>←</kbd> / <kbd>→</kbd>.
- **Тусклые цвета** — Проверьте, что `echo $TERM` указывает на 256-цветный терминал (например, `xterm-256color`).
- **Терминал слишком мал** — Увеличьте окно минимум до `50×16` или нажмите <kbd>Q</kbd> для выхода.

---

## Удаление

```bash
make uninstall
# или:
pip uninstall taptype -y
```

---

## Лицензия и атрибуция

- **Код** — [лицензия MIT](LICENSE)
- **Аудиосэмплы** — записи механических переключателей NK Cream в [`assets/sounds/`](assets/sounds/LICENSE) (лицензия MIT)
