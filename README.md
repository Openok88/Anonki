# Telegram Anonymous Confessions Bot

Простой бот для пересылки сообщений из лички в публичный канал. Сообщения публикуются анонимно, при желании можно сохранять автора в базе.

## Возможности
- /start
- пересылка сообщений в канал
- хранение пользователей и сообщений в SQLite

## Требования
- Python 3.12+

## Установка
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Настройка
Создай переменные окружения:
```powershell
setx BOT_TOKEN "ВАШ_ТОКЕН"
setx CHANNEL_USERNAME "@ваш_канал"
```
Перезапусти терминал после setx.

## Запуск
```powershell
python bot.py
```

## Важно
- Бота нужно сделать админом канала с правом публикации.
- Не публикуй токен в GitHub.
