#!/usr/bin/env bash
# Быстрый деплой на Vercel

echo "🚀 Деплой Language Learning Reader на Vercel"
echo ""

# Проверка Vercel CLI
if ! command -v vercel &> /dev/null; then
    echo "📦 Установка Vercel CLI..."
    npm install -g vercel
fi

echo "🔐 Вход в Vercel (если не залогинены)..."
vercel login

echo "🚀 Деплой..."
vercel --prod

echo ""
echo "✅ Готово! Ваш проект доступен по URL, который вернул Vercel"
echo ""
echo "📝 Не забудьте добавить SECRET_KEY в настройках Vercel:"
echo "   Settings → Environment Variables → SECRET_KEY"
echo "   Значение: $(openssl rand -hex 32 2>/dev/null || python3 -c 'import secrets; print(secrets.token_hex(32))')"