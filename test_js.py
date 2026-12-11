import requests
from bs4 import BeautifulSoup

response = requests.get("https://quotes.toscrape.com/js/")
soup = BeautifulSoup(response.text, "html.parser")
quotes = soup.find_all("div", class_="quote")

print(f"Статус ответа: {response.status_code}")
print(f"Цитат найдено через requests: {len(quotes)}")
