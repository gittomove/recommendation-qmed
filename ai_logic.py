# ai_logic.py
from openai import OpenAI
import os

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
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    if not OPENAI_API_KEY:
        print("OPENAI_API_KEY не установлен")
        return None
    
    client = OpenAI(api_key=OPENAI_API_KEY)
    survey_text = format_survey_for_ai(answers)
    
    zone_context = {
        "Зеленая": "Показатели в норме. Дай общие рекомендации по поддержанию здоровья.",
        "Желтая": "Показатели требуют внимания. Дай рекомендации по коррекции состояния.",
        "Красная": "КРИТИЧЕСКОЕ состояние! Настоятельно рекомендуй немедленно обратиться к врачу."
    }
    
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
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": survey_text}
            ],
            temperature=0.7,
            max_tokens=800
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI Error: {e}")
        return None
