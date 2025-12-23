from flask import Flask, request, jsonify
from model_service import model_service

app = Flask(__name__)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    summary_text = data.get('summary', '') 

    if not summary_text:
        return jsonify({"error": "No summary provided"}), 400

    if len(summary_text) < 10:
         return jsonify({"error": "Summary too short"}), 400

    result = model_service.analyze_summary(summary_text)
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
