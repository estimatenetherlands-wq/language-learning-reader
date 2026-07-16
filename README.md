# Language Learning Reader - Vercel Deployment

Интерактивное приложение для чтения книг на английском с мгновенным переводом слов.

## Возможности

- 📚 Загрузка книг: PDF, EPUB, DOCX, TXT
- 🔍 Клик/hover на любое слово → мгновенный перевод
- 🌐 Деплой на Vercel (serverless functions)
- 📱 Адаптивный дизайн

## Локальный запуск

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск
python run.py
# или
python -m api.index
```

Откройте http://localhost:5000

## Деплой на Vercel

### Вариант 1: Через Vercel CLI

```bash
# Установка Vercel CLI
npm i -g vercel

# В папке проекта
vercel

# Следуйте инструкциям:
# - Set up and deploy? Y
# - Which scope? (ваш аккаунт)
# - Link to existing project? N
# - Project name: language-learning-reader
# - Directory: ./
```

### Вариант 2: Через GitHub + Vercel Dashboard

1. Залейте проект на GitHub
2. Зайдите на vercel.com → New Project
3. Import Git Repository
4. Framework Preset: **Other**
5. Build Command: (оставить пустым)
6. Output Directory: (оставить пустым)
7. Deploy

### Настройка переменных окружения в Vercel

В настройках проекта (Settings → Environment Variables):
- `SECRET_KEY` - случайная строка для сессий (например: `openssl rand -hex 32`)

## Структура проекта

```
├── api/
│   └── index.py          # Vercel serverless function (Flask app)
├── templates/
│   └── index.html        # SPA с загрузкой и чтением
├── static/               # Статические файлы (CSS, JS)
├── requirements.txt      # Python зависимости
├── vercel.json           # Конфигурация Vercel
└── .vercelignore         # Игнорируемые файлы
```

## Как это работает

1. **Frontend** (templates/index.html) - SPA на чистом JS
2. **API** (api/index.py) - Flask serverless функции:
   - `POST /api/upload` - загрузка и парсинг книги
   - `GET /api/translate?word=` - перевод слова
   - `GET /api/health` - health check

## Перевод слов

Использует бесплатный API: https://api.dictionaryapi.dev
- Английские определения
- Примеры использования
- Части речи

## Ограничения Vercel

- Serverless functions: max 10s execution (Pro: 60s)
- Payload limit: 4.5MB (для больших файлов нужен другой подход)
- Cold starts на бесплатном тарифе

## Альтернативы для продакшена

Для больших файлов и лучшей производительности:
- **Railway** / **Render** / **Fly.io** - полноценные контейнеры
- **PythonAnywhere** - специализированный Python хостинг
- **VPS** + Docker + Nginx

## Лицензия

MIT