from openai import OpenAI

import os
from dotenv import load_dotenv
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_BASE_URL" or "https://aipipe.org/openai/v1"))


text = "Great product, but shipping slow."  # Test comment

resp = client.chat.completions.create(model="gpt-3.5-turbo",
messages=[{"role": "user", "content": f"Analyze in 2-3 key points/themes. Classify sentiment: optimistic/pessimistic/balanced. Text: {text}"}])
analysis = resp.choices[0].message.content
print(analysis)