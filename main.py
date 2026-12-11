import requests
from bs4 import BeautifulSoup

print("Parser is starting...")

url = "https://httpbin.org/html"
response = requests.get(url)

if response.status_code == 200:
    print("Статус: 200 (Успех!)")
    
    # Создаём объект BeautifulSoup для разбора HTML
    # 'html.parser' — это встроенный в Python инструмент для чтения HTML
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 1. Ищем заголовок (тег <h1>)
    title_tag = soup.find('h1')
    title = title_tag.get_text(strip=True) if title_tag else "Заголовок не найден"
    print(f"Заголовок страницы: {title}")
    
    # 2. Ищем первый абзац (тег <p>)
    first_paragraph_tag = soup.find('p')
    first_paragraph = first_paragraph_tag.get_text(strip=True) if first_paragraph_tag else "Текст не найден"
    print(f"Первый абзац: {first_paragraph}")
    
    # 3. (Бонус) Выводим все ссылки на странице
    print("\nСсылки на странице:")
    for link in soup.find_all('a'):
        href = link.get('href')
        text = link.get_text(strip=True)
        print(f"- {text}: {href}")
else:
    print(f"Ошибка: статус {response.status_code}")
