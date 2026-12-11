import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook

BASE_URL = "https://quotes.toscrape.com/"
OUTPUT_FILE = "quotes.xlsx"
MAX_PAGES = 3

print("Parser is starting...")

all_quotes = []

for page in range(1, MAX_PAGES + 1):
    url = f"{BASE_URL}page/{page}/"
    print(f"Обрабатываем страницу: {url}")

    response = requests.get(url)

    if response.status_code != 200:
        print(f"Ошибка: сервер вернул статус {response.status_code}")
        break

    soup = BeautifulSoup(response.text, "html.parser")

    # Каждая цитата лежит в блоке <div class="quote">
    quotes_on_page = soup.find_all("div", class_="quote")

    for q in quotes_on_page:
        # Автор — в <small class="author">
        author_tag = q.find("small", class_="author")
        author = author_tag.get_text(strip=True) if author_tag else "Неизвестен"

        # Цитата — в <span class="text">
        text_tag = q.find("span", class_="text")
        text = text_tag.get_text(strip=True) if text_tag else ""

        # Теги — список ссылок <a class="tag"> внутри div.tags
        tags_div = q.find("div", class_="tags")
        tags = []
        if tags_div:
            tags = [a.get_text(strip=True) for a in tags_div.find_all("a", class_="tag")]

        all_quotes.append({
            "author": author,
            "text": text,
            "tags": ", ".join(tags)
        })

# Сохраняем в Excel
if all_quotes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Цитаты"

    # Шапка таблицы
    ws.append(["Автор", "Цитата", "Теги"])

    # Данные
    for quote in all_quotes:
        ws.append([quote["author"], quote["text"], quote["tags"]])

    # Красивые жирные заголовки — маленький бонус
    for cell in ws[1]:
        cell.font = cell.font.copy(bold=True)

    # Ширина колонок, чтобы не было «в одну букву»
    ws.column_dimensions["A"].width = 25
    ws.column_dimensions["B"].width = 80
    ws.column_dimensions["C"].width = 40

    wb.save(OUTPUT_FILE)
    print(f"\nГотово! Сохранено {len(all_quotes)} цитат в файл {OUTPUT_FILE}")
else:
    print("\nНичего не найдено.")
