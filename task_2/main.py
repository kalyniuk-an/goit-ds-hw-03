
import os
import json
import requests

from bs4 import BeautifulSoup
from pymongo import MongoClient
from dotenv import load_dotenv
from urllib.parse import urljoin


BASE_URL = "https://quotes.toscrape.com/"


def get_quotes():
    """Збирає всі цитати та посилання на унікальних авторів із сайту."""

    quotes_data = []
    authors_urls = set()

    url = BASE_URL

    while url:
        print(f"Обробляємо сторінку: {url}")

        response = requests.get(url, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")

        quotes = soup.find_all("div", class_="quote")

        for quote in quotes:
            text = quote.find("span", class_="text").text
            author = quote.find("small", class_="author").text

            # Отримуємо посилання на сторінку автора
            author_link = quote.find("small", class_="author").find_next("a")
            author_url = urljoin(BASE_URL, author_link["href"])
            authors_urls.add(author_url)

            # Збираємо теги цитати
            tags = quote.find_all("a", class_="tag")
            tags_list = [tag.text for tag in tags]

            quote_dict = {
                "tags": tags_list,
                "author": author,
                "quote": text
            }

            quotes_data.append(quote_dict)

        # Перевіряємо наявність наступної сторінки
        next_page = soup.find("li", class_="next")

        if next_page:
            next_url = next_page.find("a")["href"]
            url = urljoin(BASE_URL, next_url)
        else:
            url = None

    print(f"Унікальних авторів: {len(authors_urls)}")
    print(f"Зібрано цитат: {len(quotes_data)}")

    return quotes_data, authors_urls


def get_authors(authors_urls):
    """Збирає інформацію про авторів із їхніх сторінок."""

    authors_data = []

    for author_url in authors_urls:
        response = requests.get(author_url, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")

        author = {
            "fullname": soup.find("h3", class_="author-title").text.strip(),
            "born_date": soup.find("span", class_="author-born-date").text.strip(),
            "born_location": soup.find("span", class_="author-born-location").text.strip(),
            "description": soup.find("div", class_="author-description").text.strip()
        }

        authors_data.append(author)

    print(f"Зібрано авторів: {len(authors_data)}")

    return authors_data


def save_to_json(data, filename):
    """Зберігає отримані дані у JSON-файл."""

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    print(f"Дані збережено у файл: {filename}")


def upload_to_mongodb(collection, data, collection_name):
    """Очищає колекцію та завантажує в неї нові дані."""

    # Очищаємо колекцію перед завантаженням
    collection.delete_many({})

    if data:
        result = collection.insert_many(data)
        print(
            f"У MongoDB додано документів у {collection_name}: "
            f"{len(result.inserted_ids)}"
        )
    else:
        print(f"Немає даних для завантаження у {collection_name}")


def main():
    """Виконує основні етапи збору та збереження даних."""

    load_dotenv()

    mongo_url = os.getenv("MONGO_URL")

    if not mongo_url:
        raise ValueError("Не знайдено MONGO_URL у файлі .env")

    client = MongoClient(mongo_url)

    try:
        # Перевіряємо підключення до MongoDB Atlas
        client.admin.command("ping")
        print("Успішне підключення до MongoDB Atlas!")

        db = client["quotes_db"]

        quotes_collection = db["quotes"]
        authors_collection = db["authors"]

        # Збираємо цитати та посилання на авторів
        quotes_data, authors_urls = get_quotes()

        # Збираємо інформацію про авторів
        authors_data = get_authors(authors_urls)

        # Зберігаємо дані у JSON-файли
        save_to_json(quotes_data, "task_2/quotes.json")
        save_to_json(authors_data, "task_2/authors.json")

        # Завантажуємо дані у MongoDB
        upload_to_mongodb(quotes_collection, quotes_data, "quotes")
        upload_to_mongodb(authors_collection, authors_data, "authors")

        print("Збір та збереження даних завершено!")

    finally:
        client.close()
        print("З'єднання з MongoDB закрито.")


if __name__ == "__main__":
    main()
