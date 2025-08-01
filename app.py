from flask import Flask, render_template, request, jsonify
from PyPDF2 import PdfReader
import re

app = Flask(__name__)
MASA_JEDNOSTKOWA = {6:0.222,8:0.395,10:0.617,12:0.888,14:1.21,16:1.58,18:2.00,20:2.47,22:2.98,25:3.85,28:4.83,32:6.31,40:9.87}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/licz-stal', methods=['POST'])
def calc():
    files = request.files.getlist('files')
    data = []
    for f in files:
        reader = PdfReader(f)
        text = ''.join(page.extract_text() or '' for page in reader.pages)
        for s, l in re.findall(r'[Øφ]?(\d{1,2})\s*[-–]?\s*(\d+(?:[\.,]\d+)?)\s*m', text, flags=re.IGNORECASE):
            data.append((int(s), float(l.replace(',', '.'))))
    grouped, total = {}, 0
    for s, l in data:
        w = MASA_JEDNOSTKOWA.get(s, 0) * l
        grouped[s] = grouped.get(s, 0) + w
        total += w
    return jsonify(total=total, details=[{'srednica': k, 'waga': v} for k, v in grouped.items()])