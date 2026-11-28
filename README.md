# AI Hub PC — локальный ИИ-сервис для вашего компьютера

Единый REST API над локальными нейросетями: чат-модель (Ollama), распознавание речи (faster-whisper) и модуль изображений (Stable Diffusion через ComfyUI API). Всё работает на своём ПК, без облаков и без оплаты за токены.

## Зачем нужен
- Заменяет ChatGPT/Claude локальной моделью: приватные данные не уходят из дома.
- Даёт одинаковый API для разных нейросетей — фронтенд не знает, что «под капотом».
- Позволяет быстро переключать модели (llama3, qwen, deepseek и т.д.) без переписывания кода.

## Какие проблемы решает
1. **Приватность** — переписки и голосовые файлы не покидают машину.
2. **Скорость прототипирования** — один интерфейс `/api/*` для чата, транскрипции и картинок.
3. **Оффлайн** — интернет нужен только чтобы один раз скачать модели.
4. **Тестируемость** — зависимости подменяются через DI, поэтому сервис проверяется даже без запущенного Ollama.

## Стек
| Слой | Технология |
|---|---|
| Язык | Python 3.11+ |
| API | FastAPI + Uvicorn |
| Чат | Ollama (HTTP API, SSE-стриминг) |
| Речь | faster-whisper |
| Изображения | ComfyUI (HTTP API) |
| Тесты | pytest + httpx (TestClient) |
| Инфра | Docker Compose, .env |

## Быстрый старт (без Docker)
```bash
# 1. Установить зависимости
pip install -r requirements.txt

# 2. Поднять Ollama и скачать модель
ollama pull llama3:8b

# 3. Скопировать настройки
cp .env.example .env

# 4. Запустить
uvicorn app.main:app --reload

# 5. Открыть Swagger
# http://127.0.0.1:8000/docs
```

## Быстрый старт (Docker)
```bash
cp .env.example .env
docker compose up --build
```

## Транскрипция на Windows с GPU (faster-whisper)
Транскрипция использует `faster-whisper` (ctranslate2), который требует CUDA-библиотеки. Проверено на Windows + NVIDIA:
1. Используйте **Python 3.12** (`faster-whisper` не ставится на Python 3.15 — нет `onnxruntime`).
2. Установите зависимости и совместимый PyAV (без него падает `metadata_errors`):
   ```bash
   pip install -r requirements.txt
   pip install "av<14"
   ```
3. Поставьте CUDA-библиотеки, которые ctranslate2 ищет по имени (`cublas64_12.dll`, `cudnn`):
   ```bash
   pip install nvidia-cublas-cu12 nvidia-cudnn-cu12
   ```
   Если их нет в `PATH`, добавьте папки пакетов при запуске (Windows):
   ```powershell
   $env:PATH = ".venv\Lib\site-packages\nvidia\cublas\bin;.venv\Lib\site-packages\nvidia\cudnn\bin;" + $env:PATH
   ```
4. Запустите и проверьте транскрипцию образцом `samples/test_audio.wav`. Модель whisper скачается при первом запросе.

## Проверка
```bash
pytest -v
```
Все 6 тестов должны пройти (health, models, chat, валидация, не-стриминговый чат, отклонение неверного формата аудио).

### Прогон в Postman
1. Поднимите сервис (см. «Быстрый старт») и удостоверьтесь, что Ollama запущен, а модель `llama3:8b` скачана (`ollama pull llama3:8b`).
2. Для запроса **Transcribe** нужна работающая библиотека `faster-whisper` — модель скачается при первом запросе. Образец аудио есть в `samples/test_audio.wav`.
3. Для **Generate image** запустите ComfyUI на `http://localhost:8188` (иначе вернётся 503 — это штатное поведение).
4. В Postman: **Import → drag-and-drop `postman_collection.json`**, затем прогоняйте запросы по порядку: Health → Models → Chat → Chat (stream) → Transcribe → Generate image.
5. Переменная `base` уже указывает на `http://127.0.0.1:8000` — менять не нужно.

## Фичи
- `POST /api/chat` — чат с любой моделью Ollama, режим стриминга по SSE.
- `GET /api/models` — список установленных моделей + переключение модели в рантайме.
- `POST /api/transcribe` — загрузка аудиофайла, транскрипция с таймкодами (файл сохраняется на диск, путь возвращается в ответе).
- `POST /api/images/generate` — генерация картинки через ComfyUI (если запущен), иначе модуль возвращает понятную ошибку 503.
- `GET /health` — health-check с пингом до Ollama.
- Swagger UI из коробки.

## Структура проекта
```
ai-hub-pc/
├── app/
│   ├── main.py            # входная точка, CORS, роутеры
│   ├── config.py          # .env-настройки
│   ├── schemas.py         # Pydantic-модели
│   ├── dependencies.py    # DI: подмена клиентов в тестах
│   ├── services/
│   │   ├── ollama_client.py
│   │   └── whisper_service.py
│   └── routers/
│       ├── chat.py
│       ├── models.py
│       ├── audio.py
│       └── images.py
├── tests/
│   ├── conftest.py
│   └── test_api.py
├── samples/
│   └── test_audio.wav      # образец для запроса Transcribe
├── docker-compose.yml
├── postman_collection.json
├── PITCH.md               # сценарий выступления на 5 минут
├── requirements.txt
└── .env.example
```
