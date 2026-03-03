import random

import requests
from mtranslate import translate
import re


BASE_URL = "https://herahaven.com/api/user"
# Твой конкретный ID модели
TARGET_MODEL_ID = "a22ad10a-1d1a-431b-9f6a-f1819c618220"

#Модель берется с сайта https://herahaven.com/ Начинаем рандомный чат, переходим в ссылку и 
#там будет что-то типо: "https://herahaven.com/chat?modelId=a22ad10a-1d1a-431b-9f6a-f1819c618220", 
#вам надо вставить свою  a22ad10a-1d1a-431b-9f6a-f1819c618220 выше


HEADERS = {
    "accept": "application/json, text/plain, */*",
    "accept-language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    "content-type": "application/json",
    "origin": "https://herahaven.com",
    "priority": "u=1, i",
}


def send_post_request(url, data):
    response = requests.post(url, headers=HEADERS, json=data)
    response.raise_for_status()
    return response.json()


def get_chat_response(user_message):
    data = {
        "newMessage": {
            "type": "text",
            "role": "user",
            "content": f"send photo {user_message}",
            "gift": None
        },
        "modelId": TARGET_MODEL_ID,
        "chatSessionId": random.randint(1, 1000),
        "chatSessionTimeElapsed": 0,
        "tempGender": "male"
    }

    response_data = send_post_request(f"{BASE_URL}/chat", data)
    messages = response_data.get("newMessages", [{}])
    first_msg = messages[0]
    content = first_msg.get("content", "")
    message_id = first_msg.get("id")

    return content, message_id


def get_image_url(message_id):
    """Запрос ссылки на само изображение."""
    data = {
        "modelId": TARGET_MODEL_ID,
        "messageId": message_id
    }
    try:
        response_data = send_post_request(f"{BASE_URL}/buy-message", data)
        image_path = response_data.get("image")
        if image_path:
            return "https://prod.hhcdn.io/" + image_path
    except Exception as e:
        return f"Ошибка при получении фото: {e}"
    return None


def main():
    print(f"--- Чат с моделью {TARGET_MODEL_ID} ---")
    print("Введите 'exit' для выхода.")

    while True:
        user_input = input("\nВы: ")

        if user_input.lower() in ['exit', 'quit', 'выход']:
            break

        english_prompt = translate(user_input, 'en', 'auto')

        print("Ожидание ответа...")
        try:
            text_reply, msg_id = get_chat_response(english_prompt)

            if msg_id:
                img_url = get_image_url(msg_id)
                if img_url:
                    print(f"Фото: {img_url}")

                if text_reply:
                    russian_reply = translate(text_reply, 'ru', 'en')
                    print(f"Модель: {russian_reply}")
            else:
                # Если только текст
                russian_reply = translate(text_reply, 'ru', 'en')
                print(f"Модель: {russian_reply}")

        except Exception as e:
            print(f"Произошла ошибка: {e}")


if __name__ == '__main__':
    main()
