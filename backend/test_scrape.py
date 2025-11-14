import requests
import json

# 测试数据爬取API
url = "http://localhost:5000/api/scrape/data"
data = {
    "num_records": 50
}

response = requests.post(url, json=data)
print("Status Code:", response.status_code)
print("Response:", response.json())