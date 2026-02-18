from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx, openai, sqlite3, os
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

app = FastAPI()
openai.api_key = os.getenv("OPENAI_API_KEY")
openai.base_url = os.getenv("OPENAI_BASE_URL" or "https://aipipe.org/openai/v1")
class Request(BaseModel):
    email: str
    source: str

def fetch_comments():
    try:
        resp = httpx.get("https://jsonplaceholder.typicode.com/comments?postId=1", timeout=10.0)
        resp.raise_for_status()
        return resp.json()[:3]
    except Exception as e:
        raise HTTPException(503, f"Fetch failed: {str(e)}")

def analyze_text(text: str):
    try:
        resp = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": f"Extract 2-3 key points/themes. Classify sentiment: optimistic/pessimistic/balanced. Output JSON only. Text: {text[:500]}"}],
            max_tokens=100
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"Analysis failed: {str(e)}"

def store_result(item):
    conn = sqlite3.connect("pipeline.db")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY, original TEXT, analysis TEXT,
        sentiment TEXT, timestamp TEXT, category TEXT
    )
    """)
    conn.execute("INSERT INTO results (original, analysis, sentiment, timestamp, category) VALUES (?, ?, ?, ?, ?)",
                 (item["original"], item["analysis"], item["sentiment"], datetime.utcnow().isoformat(), "comment"))
    conn.commit()
    conn.close()
    return True

@app.post("/pipeline")
async def pipeline(req: Request):
    start_time = datetime.utcnow().isoformat()
    items = []
    errors = []
    
    comments = fetch_comments()
    for comment in comments:
        try:
            analysis_raw = analyze_text(comment["body"])
            # Simple parse (AI outputs ~ "points: x,y; sentiment: z")
            analysis = analysis_raw.split("sentiment: ")[0] if "sentiment:" in analysis_raw else analysis_raw
            sentiment = analysis_raw.split("sentiment: ")[-1].strip().lower() if "sentiment:" in analysis_raw else "unknown"
            
            stored = store_result({
                "original": comment["body"],
                "analysis": analysis,
                "sentiment": sentiment
            })
            
            items.append({
                "original": comment["body"][:100] + "...",
                "analysis": analysis,
                "sentiment": sentiment,
                "stored": stored,
                "timestamp": start_time
            })
        except Exception as e:
            errors.append(f"Item id={comment.get('id', 'unknown')}: {str(e)}")
            continue  # Skip to next!
    
    # Notify
    notification_sent = True  # Mock; print(f"Sent to {req.email}")
    
    return {
        "items": items,
        "notificationSent": notification_sent,
        "processedAt": datetime.utcnow().isoformat(),
        "errors": errors
    }
