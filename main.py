from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from openpyxl import Workbook

BASE_URL = "https://quotes.toscrape.com/"
OUTPUT_FILE = "quotes_selenium.xlsx"
MAX_PAGES = 3

# Настраиваем браузер
options = webdriver.ChromeOptions()
options.add_argument("--headless")  # браузер работает в фоне; удали строку, если хочешь видеть окно
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

print("Запускаем браузер...")
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 10)

all_quotes = []

try:
    for page in range(1, MAX_PAGES + 1):
        url = f"{BASE_URL}page/{page}/"
        print(f"Обрабатываем страницу: {url}")

        driver.get(url)

        # Ждём, пока на странице появится хотя бы один блок цитаты
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote")))

        # Браузер уже отрисовал страницу — забираем готовый HTML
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

finally:
    driver.quit()
    print("Браузер закрыт.")

# Сохраняем в Excel
if all_quotes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Цитаты (Selenium)"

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
    print("\nДанных не набралось.")
