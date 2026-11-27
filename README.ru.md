<p align="right">
  <a href="README.md">English</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a>
</p>

# taptype

Минималистичный терминальный тренажёр печати в стиле Monkeytype.  
**Строчные английские слова • Режимы 30s / 50s • Звук NK Cream • Кроссплатформенность**

<p align="center">
  <img src="docs/screenshots/typing.png" alt="taptype экран печати" width="760" />
</p>

<p align="center">
  <img src="docs/screenshots/results.png" alt="taptype результаты и график WPM" width="760" />
</p>

---

## Возможности

- **Точная логика Monkeytype** — не набранные слова отображаются серым, верные символы ярко-белым, ошибки кораллово-красным, лишние символы тёмно-красным, а текущий символ выделен ровным немигающим золотым курсором.
- **Палитра Serika Dark (256 цветов)** — тёплый золотой таймер, высокая контрастность и свободный межстрочный интервал, адаптирующийся под компактные и большие терминалы (от `50×16`).
- **Строгий Backspace** — `Space` фиксирует текущее слово и переходит к следующему; `Backspace` редактирует только активное слово (`Ctrl+Backspace` / `Ctrl+W` очищает слово целиком).
- **Словарь на 5 186 слов** — отобранные строчные английские слова с защитой от недавних повторов.
- **Звук механических переключателей NK Cream** — реальные сэмплы NK Cream (лицензия MIT, `assets/sounds/`) с вариантами для `space`, `backspace`, `enter` и 5 вариантами для букв без повтора подряд; воспроизведение из RAM через CoreAudio `AudioQueue` (с автопаузой при простое) на macOS, `libpulse-simple` / CLI-резерв на Linux и `winsound` (`SND_MEMORY`) на Windows. Переключение — `M` (`Shift+M`).
- **Живая статистика и график WPM** — таймер, WPM и точность в реальном времени, а после завершения — сводка `wpm / raw / acc / chars / time` и масштабируемый график `█ / ░`.
- **Ноль лишних зависимостей** — только стандартная библиотека Python на macOS и Linux (`windows-curses` устанавливается автоматически на Windows).

---

## Установка

### Требования

- Python 3.8+
- Терминал macOS, Linux или Windows с поддержкой 256 цветов (`xterm-256color`, iTerm2, Kitty, Alacritty, Windows Terminal)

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

### Windows (PowerShell)

```powershell
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\Activate.ps1
pip install .
python main.py
```

### Windows (Command Prompt / CMD)

```cmd
git clone https://github.com/taptype/taptype.git
cd taptype

python -m venv venv
venv\Scripts\activate.bat
pip install .
python main.py
```

> `pip install .` автоматически устанавливает `windows-curses` на Windows и не требует внешних пакетов на macOS и Linux.

---

## Использование

```bash
python main.py             # запустить тест печати (режим 30s)
python -m taptype          # запуск как модуль
python main.py --help      # справка CLI
python main.py --version   # версия
```

### Горячие клавиши

| Клавиша | Действие |
|---------|----------|
| `a–z` | Старт таймера с первого нажатия и ввод текста |
| `Space` | Завершить текущее слово и перейти к следующему |
| `Backspace` | Удалить символ в текущем слове |
| `Ctrl+Backspace` / `Ctrl+W` | Очистить текущее слово |
| `Tab` | Перезапустить тест |
| `Esc` | Сбросить тест |
| `1` | Режим 30s |
| `2` | Режим 50s |
| `M` (`Shift+M`) | Вкл/выкл звук (`m` вводится как буква; на экране результатов работают `m`/`M`) |
| `Q` (`Shift+Q`) | Выход (`q` всегда вводится как буква) |
| `Ctrl+C` | Выход |

### Подсчёт результатов

- **WPM**: `(верные_символы + верные_пробелы) / 5 / минуты`
- **Raw WPM**: `все_нажатия / 5 / минуты`
- **Точность (Acc)**: `верные_символы / всего_набрано_символов * 100`

---

## Структура проекта

```text
taptype/
├── .github/workflows/ci.yml   # Кроссплатформенный CI (Linux, macOS, Windows)
├── docs/screenshots/          # Скриншоты для README
├── assets/sounds/             # WAV-сэмплы NK Cream + LICENSE
├── main.py                    # Точка входа (python main.py)
├── pyproject.toml             # Метаданные пакета, ресурсы и настройки инструментов
├── requirements.txt           # Заметка о зависимостях (windows-curses на win32)
├── Makefile                   # venv, run, test, lint, typecheck, clean, uninstall
├── LICENSE                    # MIT
├── tests/                     # Модульные тесты
└── taptype/
    ├── __init__.py            # Версия пакета
    ├── __main__.py            # Точка входа python -m taptype
    ├── app.py                 # Curses UI, цикл событий, статистика, график WPM
    ├── engine.py              # Чистая логика сессии, перенос строк, подсчёт
    ├── words.py               # Словарь на 5 186 слов и генератор последовательностей
    ├── sound.py               # Полифонический RAM-микшер и аудио-бэкенды
    └── theme.py               # Палитра Serika Dark (256 цветов) и цветовые пары
```

---

## Разработка

```bash
make dev                                       # установка в режиме редактирования с pytest, ruff, mypy
make test                                      # запуск pytest
python -m unittest discover -s tests -v        # запуск тестов через unittest
make lint                                      # проверка ruff
make typecheck                                 # проверка типов mypy
make check                                     # проверка синтаксиса + pytest
make clean                                     # очистка кэшей и артефактов сборки
```

---

## Устранение неполадок

- **Нет звука**: Нажмите `M` (`Shift+M`), чтобы включить звук. На Linux убедитесь, что установлен `libpulse` (`paplay` / `pw-play`) или `aplay`.
- **`q` или `m` не выходят / не отключают звук**: Строчные `q` и `m` предназначены для ввода в словах; используйте `Q` (`Shift+Q`) для выхода и `M` (`Shift+M`) для звука.
- **Тусклые цвета**: Убедитесь, что `echo $TERM` указывает на 256-цветный терминал (например, `xterm-256color`).
- **Терминал слишком мал**: Увеличьте окно минимум до `50×16` или нажмите `Q` для выхода.

---

## Удаление

```bash
make uninstall
# или:
pip uninstall taptype -y
```

---

## Лицензия и атрибуция

- Код: [лицензия MIT](LICENSE)
- Аудиосэмплы: записи механических переключателей NK Cream в [`assets/sounds/`](assets/sounds/LICENSE) (лицензия MIT)
