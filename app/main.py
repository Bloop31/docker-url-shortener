from fastapi import FastAPI
from pydantic import BaseModel
import redis
import random 
import string
app=FastAPI()
r=redis.Redis(
    host="redis",
    port=6379,
    decode_responses=True
)

class URLRequest(BaseModel):
    url:str
def generate_code(length=6):
    chars=string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

@app.get("/")
def home():
    return {"message":"Docker URL shortener Running"}

@app.post("/shorten")
def shorten_url(request: URLRequest):

    short_code = generate_code()

    r.set(short_code, request.url)

    return {
        "short_url": f"http://localhost/{short_code}"
    }

@app.get("/{short_code}")
def redirect_url(short_code: str):

    original_url = r.get(short_code)

    if not original_url:
        return {"error": "URL not found"}

    return {
        "original_url": original_url
    }