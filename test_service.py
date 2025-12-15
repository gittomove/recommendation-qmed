import requests
import json

def test_ai_service():
    url = "http://localhost:5000/ai/recommend"
    
    payload = {
        "answers": [
            {"question_id": 1, "answer_text": "130/90"},
            {"question_id": 2, "answer_text": "91.0"},
            {"question_id": 3, "answer_text": "95"},
            {"question_id": 5, "answer_id": 14},
            {"question_id": 6, "answer_id": 17},
            {"question_id": 7, "answer_text": "нет"}
        ],
        "zone": "Зеленая"
    }
    
    response = requests.post(url, json=payload)
    
    print("Status:", response.status_code)
    print("Response:", json.dumps(response.json(), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    test_ai_service()