from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import sys
import importlib.util
from werkzeug.utils import secure_filename

# Import pdf-parse module
spec = importlib.util.spec_from_file_location("pdf_parse", "pdf-parse.py")
pdf_parse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pdf_parse)

extract_text = pdf_parse.extract_text
extract_abstract = pdf_parse.extract_abstract

app = Flask(__name__, static_folder='frontend/dist', static_url_path='')
app.config['UPLOAD_FOLDER'] = '/tmp/uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return send_from_directory('frontend/dist', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    if path != '' and os.path.exists(os.path.join('frontend/dist', path)):
        return send_from_directory('frontend/dist', path)
    return send_from_directory('frontend/dist', 'index.html')


@app.route('/extract', methods=['POST'])
def extract():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Only PDF files are allowed'}), 400

    try:
        # Save the uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Extract text and abstract
        text = extract_text(filepath)
        abstract = extract_abstract(text)

        # Clean up
        os.remove(filepath)

        if abstract:
            return jsonify({'abstract': abstract, 'success': True})
        else:
            return jsonify({'error': 'Could not extract abstract from PDF', 'success': False}), 400

    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500


if __name__ == '__main__':
    app.run(debug=True, port=3000)
