import requests
from openai import OpenAI
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PATIENT_TOKEN = os.getenv("PATIENT_TOKEN")

QUESTION_NAMES = {
    1: "Систолическое давление",
    2: "Диастолическое давление",
    3: "Вес",
    4: "Уровень сахара",
    5: "Наличие отеков",
    6: "Принимали ли вы лекарства",
    7: "Какие лекарства принимали"
}

ANSWER_OPTIONS = {
    4: "Ниже нормы (2%)",
    5: "Выше нормы (2%)",
    6: "В норме",
    10: "В норме",
    11: "Ниже нормы (20%)",
    12: "Выше нормы (20%)",
    13: "Отсутствует",
    14: "Незначительные отеки",
    15: "Выраженные отеки",
    16: "Да",
    17: "Нет"
}

def format_survey_for_ai(answers):
    survey_text = "РЕЗУЛЬТАТЫ МЕДИЦИНСКОГО ОПРОСА:\n\n"

    for answer in answers:
        q_id = answer.get("question_id")
        question_name = QUESTION_NAMES.get(q_id, f"Вопрос {q_id}")

        if "answer_text" in answer:
            value = answer["answer_text"]
            survey_text += f"• {question_name}: {value}\n"

        elif "answer_id" in answer:
            answer_id = answer["answer_id"]
            value = ANSWER_OPTIONS.get(answer_id, f"ID: {answer_id}")
            survey_text += f"• {question_name}: {value}\n"

    return survey_text

def get_ai_recommendation(answers, zone):
    if not OPENAI_API_KEY or OPENAI_API_KEY:
        print("Установи OPENAI_API_KEY!")
        return None

    client = OpenAI(api_key=OPENAI_API_KEY)
    survey_text = format_survey_for_ai(answers)

    zone_context = {
        "Зеленая": "Показатели в норме. Дай общие рекомендации по поддержанию здоровья.",
        "Желтая": "Показатели требуют внимания. Дай рекомендации по коррекции состояния.",
        "Красная": "КРИТИЧЕСКОЕ состояние! Настоятельно рекомендуй немедленно обратиться к врачу."
    }
    
    #TODO Later add medical specialist's prompts
    system_prompt = f"""
Ты - медицинский ассистент для пациентов с хроническими заболеваниями.

ЗАДАЧА: Проанализировать результаты опроса пациента с хроническими заболеваниями (ХСН, СД и др.) и дать персональные рекомендации.

КОНТЕКСТ: Пациент в зоне "{zone}". {zone_context.get(zone, "")}

ВАЖНО:
- Пиши на русском языке простым понятным языком
- Учитывай хронический характер заболеваний
- Если показатели критические - ОБЯЗАТЕЛЬНО рекомендуй срочно обратиться к врачу
- При выраженных отеках, высоком давлении или сахаре - рекомендуй консультацию
- Твои рекомендации НЕ заменяют медицинскую помощь

ФОРМАТ ОТВЕТА (краткий, 3-5 пунктов):
1. Оценка состояния: краткая оценка показателей
2. Рекомендации: 2-4 конкретных совета
3. Когда обратиться к врачу: если есть тревожные признаки
"""

    try:
        print("Отправка данных в OpenAI...")

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": survey_text}
            ],
            temperature=0.7,
            max_tokens=800
        )

        recommendation = response.choices[0].message.content
        print("Рекомендация получена!")

        return recommendation

    except Exception as e:
        print(f"Ошибка OpenAI: {e}")
        return None


def submit_survey_with_ai(survey_data):
    headers = {
        "Authorization": f"Bearer {PATIENT_TOKEN}",
        "Content-Type": "application/json"
    }

    print("Отправка опроса на backend...")

    response = requests.post(
        f"{BACKEND_URL}/survey",
        json=survey_data,
        headers=headers
    )

    if response.status_code != 200:
        print(f"Ошибка отправки: {response.status_code}")
        print(response.text)
        return None

    result = response.json()
    print(f"Опрос отправлен успешно!")
    print(f"   Зона: {result.get('zone')}")

    zone = result.get("zone", "Зеленая")
    answers = survey_data.get("answers", [])

    ai_recommendation = get_ai_recommendation(answers, zone)
    result["recommendation"] = ai_recommendation

    return result

def test_with_sample_data():
    sample_survey = {
        "survey_id": None,
        "answers": [
            {"question_id": 1, "answer_text": "130/90"},
            {"question_id": 2, "answer_text": "91.0"},
            {"question_id": 3, "answer_text": "95"},
            {"question_id": 5, "answer_id": 14},
            {"question_id": 6, "answer_id": 17},
            {"question_id": 7, "answer_text": "нет"}
        ]
    }

    print("=" * 70)
    print("AI MEDICAL RECOMMENDATIONS - TEST")
    print("=" * 70)
    print()

    survey_text = format_survey_for_ai(sample_survey["answers"])
    print(survey_text)
    print()

    zone = "Зеленая"
    recommendation = get_ai_recommendation(sample_survey["answers"], zone)

    if recommendation:
        print()
        print("=" * 70)
        print("AI РЕКОМЕНДАЦИЯ:")
        print("=" * 70)
        print(recommendation)
        print()

        expected_response = {
            "zone": "Зеленая",
            "recommendation": recommendation,
            "doctor_phone_number": ""
        }

        print("=" * 70)
        print("ОЖИДАЕМЫЙ RESPONSE (с AI):")
        print("=" * 70)
        print(json.dumps(expected_response, indent=2, ensure_ascii=False))
        print()

        filename = f"ai_recommendation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(expected_response, f, indent=2, ensure_ascii=False)

        print(f"Результат сохранён в: {filename}")
        print()

def test_live_submission():
    live_survey = {
        "survey_id": None,
        "answers": [
            {"question_id": 1, "answer_text": "130/90"},
            {"question_id": 2, "answer_text": "91.0"},
            {"question_id": 3, "answer_text": "95"},
            {"question_id": 5, "answer_id": 14},
            {"question_id": 6, "answer_id": 17},
            {"question_id": 7, "answer_text": "нет"}
        ]
    }
    
    print("=" * 70)
    print("LIVE TEST - Отправка опроса с AI")
    print("=" * 70)
    print()

    result = submit_survey_with_ai(live_survey)

    if result:
        print()
        print("=" * 70)
        print("ИТОГОВЫЙ РЕЗУЛЬТАТ:")
        print("=" * 70)
        print(json.dumps(result, indent=2, ensure_ascii=False))

def main():
    print("\n" + "=" * 70)
    print("AI MEDICAL RECOMMENDATIONS SYSTEM")
    print("=" * 70)
    print()
    print("Выбери режим:")
    print("1. TEST MODE - получить только AI рекомендацию")
    print("2. LIVE MODE - отправить опрос на сервер + получить AI рекомендацию")
    print()

    choice = input("Выбери (1 или 2): ").strip()

    if choice == "1":
        test_with_sample_data()
    elif choice == "2":
        test_live_submission()
    else:
        print("Неверный выбор")


if __name__ == "__main__":
    main()
