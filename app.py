from flask import Flask, request, jsonify
from ai_logic import get_ai_recommendation
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@app.route('/ai/recommend', methods=['POST'])
def recommend():
    try:
        data = request.json
        answers = data.get('answers', [])
        zone = data.get('zone', 'Зеленая')
        
        recommendation = get_ai_recommendation(answers, zone)
        
        if recommendation:
            return jsonify({
                "recommendation": recommendation,
                "status": "success"
            })
        else:
            return jsonify({
                "recommendation": "",
                "status": "error",
                "message": "Failed to generate recommendation"
            }), 500
            
    except Exception as e:
        return jsonify({
            "recommendation": "",
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)