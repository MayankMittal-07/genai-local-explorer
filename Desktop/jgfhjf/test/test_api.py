import requests
import time
import sys

url = "http://localhost:8000/chat"
# The endpoint is POST /chat with query param 'query'
params = {"query": "Hello, are you operational?"}

print(f"Testing {url} with params {params}...")

for i in range(30):
    try:
        response = requests.post(url, params=params)
        if response.status_code == 200:
            print("SUCCESS! Response:", response.json())
            sys.exit(0)
        else:
            print(f"Server returned status {response.status_code}: {response.text}")
            sys.exit(1)
    except requests.exceptions.ConnectionError:
        print(f"Attempt {i+1}: Waiting for server...")
        time.sleep(2)
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(2)

print("Timed out waiting for server.")
sys.exit(1)
