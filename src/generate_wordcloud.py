#!/bin/env python3

import re

import matplotlib.pyplot as plt
import nltk
from nltk.corpus import stopwords
from wordcloud import WordCloud

# Загрузка русского списка стоп-слов
nltk.download("stopwords")
russian_stopwords = set(stopwords.words("russian"))

# Дополнительные стоп-слова (можно расширить)
extra_stopwords = {
    "это",
    "также",
    "все",
    "быть",
    "ещё",
    "нет",
    "да",
    "ли",
    "он",
    "она",
    "мы",
    "они",
    "ты",
    "вы",
    "мой",
    "твой",
    "ваш",
    "их",
    "наш",
    "сам",
    "там",
    "тут",
}
all_stopwords = russian_stopwords.union(extra_stopwords)


# Функция очистки текста
def clean_text(text):
    # Убираем пунктуацию, цифры и оставляем только кириллические слова
    text = re.sub(r"[^а-яА-ЯёЁ ]", " ", text)
    # Приводим к нижнему регистру
    text = text.lower()
    # Убираем стоп-слова и короткие слова (меньше 3 букв)
    words = [
        word for word in text.split() if word not in all_stopwords and len(word) > 2
    ]
    return " ".join(words)


# Читаем файл и извлекаем сообщения
message_texts = []
with open("messages.txt", "r", encoding="utf-8") as file:
    for line in file:
        line = line.strip()
        if not line:
            continue
        parts = line.split(" - ", 1)
        if len(parts) != 2:
            continue
        subparts = parts[1].split(": ", 1)
        if len(subparts) != 2:
            continue
        message_texts.append(subparts[1])

# Объединяем текст и чистим его
all_text = " ".join(message_texts)
all_text = clean_text(all_text)

# Создаём облако слов
wordcloud = WordCloud(
    width=8000,
    height=8000,
    background_color="black",
    max_words=1000,
    # max_font_size=500,
    # min_font_size=10,
    # relative_scaling=0.001,
    # scale=2,
    stopwords=all_stopwords,
    collocations=False,
    font_path="/usr/share/fonts/TTF/DejaVuSans.ttf",
)

# Генерируем и отображаем облако слов
wordcloud.generate(all_text)

# Сохраняем в файл
wordcloud.to_file("wordcloud-500.png")
