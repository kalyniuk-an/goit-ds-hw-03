import os
from pymongo import MongoClient
from dotenv import load_dotenv


load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")

if not MONGO_URL:
    raise ValueError("Не знайдено MONGO_URL у файлі .env")

client = MongoClient(MONGO_URL)

db = client["cats"]

cats_collection = db["cats"]


def show_all_cats():
    """Виводить усіх котів із колекції cats."""
    try:
        cats = cats_collection.find()

        for cat in cats:
            print(cat)

    except Exception as e:
        print(f"Помилка отримання котів: {e}")



def find_cat_by_name(name):
    """Знаходить і виводить кота за його ім'ям."""
    try:
        cat = cats_collection.find_one({"name": name})

        if cat:
            print(cat)
        else:
            print(f"Кота з ім'ям {name} не знайдено.")

    except Exception as e:
        print(f"Помилка пошуку кота: {e}")



def update_cat_age(name, age):
    """Оновлює вік кота за його ім'ям."""
    try:
        result = cats_collection.update_one(
            {"name": name},
            {"$set": {"age":age}}
        )

        if result.matched_count:
            print(f"Вік кота {name} успішно оновлено!")
        else:
            print(f"Кота з ім'ям {name} не знайдено.")

    except Exception as e:
        print(f"Помилка оновлення віку: {e}")


def add_cat_feature(name, feature):
    """Додає нову характеристику до масиву features кота."""
    try:
        result = cats_collection.update_one(
            {"name": name},
            {"$push": {"features": feature}}
        )

        if result.matched_count:
            print(f"Характеристику додано коту {name}!")
        else:
            print(f"Кота з ім'ям {name} не знайдено.")

    except Exception as e:
        print(f"Помилка додавання характеристики: {e}")


def delete_cat(name):
    """Видаляє одного кота з колекції за ім'ям."""
    try:
        result = cats_collection.delete_one({"name": name})

        if result.deleted_count:
            print(f"Кота {name} успішно видалено!")
        else:
            print(f"Кота з ім'ям {name} не знайдено.")

    except Exception as e:
        print(f"Помилка видалення кота: {e}")


def delete_all_cats():
    """Видаляє всі документи з колекції cats."""
    try:
        result = cats_collection.delete_many({})

        print(f"Видалено котів: {result.deleted_count}")

    except Exception as e:
        print(f"Помилка видалення котів: {e}")


def add_cat(name, age, features):
    """Додає нового кота до колекції cats."""
    try:
        cat = {
            "name": name,
            "age": age,
            "features": features
        }

        result = cats_collection.insert_one(cat)

        print(f"Кота {name} успішно додано!")
        print(f"ID документа: {result.inserted_id}")

    except Exception as e:
        print(f"Помилка додавання кота: {e}")

if __name__ == "__main__":
    try:
        client.admin.command("ping")
        print("Успішне підключення до MongoDB!")

        add_cat(
            "barsik",
            3,
            ["рудий", "любить спати", "ходить в капці"]
        )
        add_cat_feature("barsik", "любить рибу")
        find_cat_by_name("barsik")
        update_cat_age("barsik", 5)
        delete_cat("barsik")
        add_cat(
            "vasy",
            3,
            ["рудий", "любить спати"]
        )
        add_cat(
            "pusy",
            2,
            ["сірий", "любить їсти"]
        )
        delete_all_cats()
        show_all_cats()
         

    except Exception as e:
        print(f"Помилка підключення: {e}")

    finally:
        client.close()
