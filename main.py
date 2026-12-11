from openpyxl.styles import Font
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from openpyxl import Workbook

BASE_URL = "https://quotes.toscrape.com/js/"
OUTPUT_FILE = "quotes_selenium_click.xlsx"

# Настраиваем браузер
options = webdriver.ChromeOptions()
# options.add_argument("--headless")  # раскомментируй, чтобы скрыть окно браузера
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

print("Запускаем браузер...")
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 10)

all_quotes = []

try:
    driver.get(BASE_URL)

    while True:
        # Ждём, пока на текущей странице появятся цитаты
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote")))

        soup = BeautifulSoup(driver.page_source, "html.parser")

        for q in soup.find_all("div", class_="quote"):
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

        # Ищем кнопку "Next"
        try:
            next_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "li.next > a")))
            print("Найдена кнопка 'Next'. Кликаем...")
            next_button.click()
        except Exception:
            print("Кнопки 'Next' больше нет. Парсинг завершён.")
            break

finally:
    driver.quit()
    print("Браузер закрыт.")

# Сохраняем в Excel
if all_quotes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Цитаты (Click Next)"

    ws.append(["Автор", "Цитата", "Теги"])

    for quote in all_quotes:
        ws.append([quote["author"], quote["text"], quote["tags"]])

    for cell in ws[1]:
        cell.font = Font(bold=True)

    ws.column_dimensions["A"].width = 25
    ws.column_dimensions["B"].width = 80
    ws.column_dimensions["C"].width = 40

    wb.save(OUTPUT_FILE)
    print(f"Готово! Сохранено {len(all_quotes)} цитат в файл {OUTPUT_FILE}")
else:
    print("Данных не набралось.")
