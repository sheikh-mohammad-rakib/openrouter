import requests

url = "http://127.0.0.1:8000/api/chat"
payload = {"message": "Write a joke about you."}

print("Sending message...")
response = requests.post(url, json=payload)

print("AI Reply:")
print(response.json()["reply"])