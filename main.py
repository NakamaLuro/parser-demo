import requests

print("Parser is starting...")

url = "https://httpbin.org/html"
response = requests.get(url)

print("Статус ответа:", response.status_code)
print("Первые 300 символов страницы:")
print(response.text[:300])
