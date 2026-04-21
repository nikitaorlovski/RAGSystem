import httpx

url = "https://api.mistral.ai/v1/chat/completions"
headers = {
    "Authorization": f"Bearer gdXLVEdLKt2KDegAZzsKdJHt8pebejC4",
}

data = {"messages": [{"role": "user", "content": "Hello, Mistral!"}]}

response = httpx.post(url, json=data, headers=headers)

print(response.status_code)
print(response.json())
