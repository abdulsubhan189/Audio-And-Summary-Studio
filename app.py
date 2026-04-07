import os
import json
from flask import Flask, render_template, request, jsonify, session, send_file
from summarizer import summarizer
from tts_service import tts_service
import tempfile

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Language options for TTS (gTTS supported)
LANGUAGES = {
    'en': 'English',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ja': 'Japanese',
    'ko': 'Korean',
    'zh-cn': 'Chinese (Simplified)',
    'ar': 'Arabic',
    'hi': 'Hindi'
}

@app.route('/')
def index():
    return render_template('index.html', languages=LANGUAGES)

@app.route('/summarize', methods=['POST'])
def summarize_text():
    data = request.json
    text = data.get('text', '')
    length = data.get('length', 'medium')
    format_type = data.get('format', 'paragraph')
    
    if not text.strip():
        return jsonify({'error': 'No text provided'}), 400
    
    summary = summarizer.summarize(text, length, format_type)
    return jsonify({'summary': summary})

@app.route('/generate-speech', methods=['POST'])
def generate_speech():
    data = request.json
    text = data.get('text', '')
    model = data.get('model', 'standard')
    lang = data.get('lang', 'en')
    speed = float(data.get('speed', 1.0))
    
    if not text.strip():
        return jsonify({'error': 'No text provided'}), 400
    
    audio_file = tts_service.generate(text, model, lang, speed)
    # Store audio path in session for download/regeneration
    session['last_audio'] = audio_file
    return jsonify({'audio_url': f'/audio/{os.path.basename(audio_file)}'})

@app.route('/audio/<filename>')
def serve_audio(filename):
    # Security: only serve from temp dir
    path = os.path.join(tempfile.gettempdir(), filename)
    if os.path.exists(path):
        return send_file(path, mimetype='audio/mpeg')
    return 'File not found', 404

@app.route('/download-audio')
def download_audio():
    if 'last_audio' in session and os.path.exists(session['last_audio']):
        return send_file(session['last_audio'], as_attachment=True, download_name='speech.mp3')
    return 'No audio generated', 404

@app.route('/regenerate', methods=['POST'])
def regenerate():
    # Re‑use the same parameters from last request? For simplicity, just call generate again.
    data = request.json
    return generate_speech()  # re‑uses logic

@app.route('/history', methods=['GET', 'POST'])
def history():
    if 'history' not in session:
        session['history'] = []
    if request.method == 'POST':
        entry = request.json
        session['history'].insert(0, entry)
        session['history'] = session['history'][:10]  # keep last 10
        session.modified = True
        return jsonify({'status': 'ok'})
    else:
        return jsonify(session['history'])

if __name__ == '__main__':
    app.run(debug=True, port=5001)