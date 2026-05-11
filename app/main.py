from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import redis
import random
import string

app = FastAPI()

# Redis connection
r = redis.Redis(
    host="redis",
    port=6379,
    decode_responses=True
)

# Request model
class URLRequest(BaseModel):
    url: str

# Generate short code
def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

# Home route
@app.get("/")
def home():
    return {
        "message": "Docker URL Shortener Running"
    }

# Health check route
@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

# Create short URL
@app.post("/shorten")
def shorten_url(request: URLRequest):

    short_code = generate_code()

    # Store URL for 24 hours
    r.setex(short_code, 86400, request.url)

    return {
        "short_url": f"http://localhost/{short_code}"
    }

# Redirect route
@app.get("/{short_code}")
def redirect_url(short_code: str):

    original_url = r.get(short_code)

    if original_url is None:
        return {
            "error": "URL not found or expired"
        }

    return RedirectResponse(url=original_url)