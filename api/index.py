import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.utils import secure_filename
import tempfile

# Create Flask app
app = Flask(__name__, 
    template_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'templates'),
    static_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static')
)

app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Configuration
UPLOAD_FOLDER = '/tmp/uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'epub', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(filepath):
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(filepath)
        text = ''
        for page in reader.pages:
            text += page.extract_text() or ''
        return text
    except Exception as e:
        print(f"PDF error: {e}")
        return ""

def extract_text_from_epub(filepath):
    try:
        import ebooklib
        from ebooklib import epub
        book = epub.read_epub(filepath)
        chapters = []
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                chapters.append(item.get_content().decode('utf-8'))
        return '\n'.join(chapters)
    except Exception as e:
        print(f"EPUB error: {e}")
        return ""

def extract_text_from_docx(filepath):
    try:
        import docx
        doc = docx.Document(filepath)
        return '\n'.join([p.text for p in doc.paragraphs])
    except Exception as e:
        print(f"DOCX error: {e}")
        return ""

def translate_word(word):
    try:
        import requests
        response = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                meanings = data[0].get('meanings', [])
                if meanings:
                    definitions = meanings[0].get('definitions', [])
                    if definitions:
                        return definitions[0].get('definition', '')
        return f"Перевод для '{word}'"
    except Exception as e:
        print(f"Translation error: {e}")
        return f"Перевод для '{word}'"

@app.route('/')
def index():
    if 'book_text' not in session:
        return render_template('index.html')
    return render_template('reader.html', text=session['book_text'], filename=session.get('filename', 'Книга'))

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

@app.route('/api/upload', methods=['POST'])
def api_upload():
    """API endpoint for file upload - returns JSON"""
    if 'file' not in request.files:
        return jsonify({'error': 'Файл не найден'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Файл не выбран'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Неподдерживаемый формат файла'}), 400
    
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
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
    
    if not text:
        return jsonify({'error': 'Не удалось извлечь текст из файла'}), 400
    
    # Store in session
    session['book_text'] = text
    session['filename'] = filename
    
    return jsonify({
        'success': True,
        'text': text,
        'filename': filename,
        'wordCount': len(text.split())
    })

@app.route('/api/translate')
def translate_api():
    word = request.args.get('word', '')
    if word:
        translation = translate_word(word)
        return jsonify({'word': word, 'translation': translation})
    return jsonify({'error': 'Слово не предоставлено'})

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok'})

# For Vercel serverless
def handler(request):
    return app(request.environ, lambda status, headers: None)

if __name__ == '__main__':
    app.run(debug=True)