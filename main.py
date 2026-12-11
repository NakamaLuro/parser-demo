import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook

BASE_URL = "https://quotes.toscrape.com/"
OUTPUT_FILE = "quotes.xlsx"
MAX_PAGES = 3
REQUEST_TIMEOUT = 10  # секунд на запрос

# Заголовки: представляемся обычным браузером, а не питоном
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
}

print("Parser is starting...")

all_quotes = []
errors = []  # сюда складываем проблемные страницы

for page in range(1, MAX_PAGES + 1):
    url = f"{BASE_URL}page/{page}/"
    print(f"Обрабатываем страницу: {url}")

    # try/except — скрипт не падает, а аккуратно переживает сбой
    try:
        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    except requests.exceptions.RequestException as e:
        print(f"Сеть подвела: {e}")
        errors.append(url)
        continue  # не break! идём к следующей странице

    if response.status_code != 200:
        print(f"Сервер вернул статус {response.status_code} — пропускаем")
        errors.append(url)
        continue

    soup = BeautifulSoup(response.text, "html.parser")
    quotes_on_page = soup.find_all("div", class_="quote")

    if not quotes_on_page:
        print("На странице не найдено ни одной цитаты — возможно, структура поменялась")
        errors.append(url)
        continue

    for q in quotes_on_page:
        author_tag = q.find("small", class_="author")
        author = author_tag.get_text(strip=True) if author_tag else "Неизвестен"

        text_tag = q.find("span", class_="text")
        text = text_tag.get_text(strip=True) if text_tag else ""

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

    ws.append(["Автор", "Цитата", "Теги"])

    for quote in all_quotes:
        ws.append([quote["author"], quote["text"], quote["tags"]])

    for cell in ws[1]:
        cell.font = cell.font.copy(bold=True)

    ws.column_dimensions["A"].width = 25
    ws.column_dimensions["B"].width = 80
    ws.column_dimensions["C"].width = 40

    wb.save(OUTPUT_FILE)
    print(f"\nГотово! Сохранено {len(all_quotes)} цитат в файл {OUTPUT_FILE}")
else:
    print("\nДанных не набралось — файл не создаём.")

# Отчёт об ошибках — профессиональная привычка
if errors:
    print("\nПроблемные страницы:")
    for url in errors:
        print(f"- {url}")
