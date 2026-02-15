import httpx
import json

url = "https://jsonplaceholder.typicode.com/comments?postId=1"
try:
    resp = httpx.get(url, timeout=10.0)
    resp.raise_for_status()  # Errors if bad
    comments = resp.json()[:3]  # First 3
    print(json.dumps(comments, indent=2))
except Exception as e:
    print(f"Fetch failed: {e}")
