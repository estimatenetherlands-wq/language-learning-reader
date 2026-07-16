#!/usr/bin/env python3
"""
Приложение Flask для чтения книг с интерактивными hover-переводами слов.
"""

import os
import tempfile
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import pdf2image
import pytesseract
from PIL import Image
import ebooklib
from ebooklib import epub
import PyPDF2
import docx
from nltk.corpus import wordnet
import requests

app = Flask(__name__)
app.secret_key = 'ваш_секретный_ключ'

# Конфигурация
UPLOAD_FOLDER = '/tmp/uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'epub', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB лимит

# Создаем папку для загрузок, если она не существует
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(filepath):
    """Извлекает текст из PDF-файла"""
    try:
        reader = PyPDF2.PdfReader(filepath)
        text = ''
        for page in reader.pages:
            text += page.extract_text()
        return text if text else ""
    except Exception as e:
        print(f"Ошибка при обработке PDF: {e}")
        return ""

def extract_text_from_epub(filepath):
    """Извлекает текст из EPUB-файла"""
    try:
        book = epub.read_epub(filepath)
        chapters = []
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                chapters.append(item.get_content().decode('utf-8'))
        return '\n'.join(chapters)
    except Exception as e:
        print(f"Ошибка при обработке EPUB: {e}")
        return ""

def extract_text_from_docx(filepath):
    """Извлекает текст из DOCX-файла"""
    try:
        doc = docx.Document(filepath)
        return '\n'.join([paragraph.text for paragraph in doc.paragraphs])
    except Exception as e:
        print(f"Ошибка при обработке DOCX: {e}")
        return ""

def translate_word(word, target_lang='ru'):
    """Переводит слово с помощью free dictionary API"""
    try:
        # Используем API словаря
        response = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}")
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                meanings = data[0].get('meanings', [])
                if meanings:
                    first_meaning = meanings[0]
                    definitions = first_meaning.get('definitions', [])
                    if definitions:
                        return definitions[0].get('definition', '')
        
        # Если не удалось найти через словарь, пробуем Google Translate API
        # (потребует API ключ, закомментировано для примера)
        return f"Перевод для '{word}'"
    except Exception as e:
        print(f"Ошибка перевода слова {word}: {e}")
        return f"Перевод для '{word}'"

@app.route('/')
def index():
    if 'book_text' not in session:
        return render_template('index.html')
    else:
        return render_template('reader.html', text=session['book_text'])

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return redirect(url_for('index'))
    
    file = request.files['file']
    if file.filename == '':
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Извлекаем текст в зависимости от типа файла
        text = ""
        if filename.endswith('.pdf'):
            text = extract_text_from_pdf(filepath)
        elif filename.endswith('.epub'):
            text = extract_text_from_epub(filepath)
        elif filename.endswith('.docx'):
            text = extract_text_from_docx(filepath)
        elif filename.endswith('.txt'):
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
        
        if text:
            session['book_text'] = text
            session['filename'] = filename
            return redirect(url_for('index'))
        else:
            return "Не удалось извлечь текст из файла"
    
    return redirect(url_for('index'))

@app.route('/api/translate')
def translate_api():
    word = request.args.get('word', '')
    if word:
        translation = translate_word(word)
        return jsonify({'word': word, 'translation': translation})
    return jsonify({'error': 'Слово не предоставлено'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
