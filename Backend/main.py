from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import instaloader
from pydantic import BaseModel
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime
import os

load_dotenv()

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mongo Connection
client = MongoClient(os.getenv("MONGO_DB"))  # mongodb://localhost:27017
db = client["project"]

profiles_col = db["profiles"]
posts_col = db["posts"]

# Instaloader Login
L = instaloader.Instaloader()

USERNAME = os.getenv("INSTAGRAM_USER")
PASSWORD = os.getenv("INSTAGRAM_PASSWORD")

if USERNAME and PASSWORD:
    try:
        L.login(USERNAME, PASSWORD)
        print(f"✅ Logged in as {USERNAME}")
    except Exception as e:
        print(f"⚠️ Login failed: {e}")

class URLRequest(BaseModel):
    url: str

@app.post("/get-post-data")
async def get_data(request: URLRequest):
    try:
        # Extract shortcode
        url_parts = request.url.strip("/").split("/")
        shortcode = (
            url_parts[-1]
            if "p" not in url_parts
            else url_parts[url_parts.index("p") + 1]
        )

        # Fetch post
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        profile = post.owner_profile

        # -------- SAVE PROFILE (Upsert) -------- #
        profiles_col.update_one(
            {"username": profile.username},
            {
                "$set": {
                    "username": profile.username,
                    "full_name": profile.full_name,
                    "followers": profile.followers,
                    "following": profile.followees,
                    "total_posts": profile.mediacount,
                    "is_verified": profile.is_verified,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )

        # -------- SAVE POST -------- #
        post_data = {
            "shortcode": shortcode,
            "username": profile.username,
            "post_likes": post.likes,
            "post_comments": post.comments,
            "media_type": "Video/Reel" if post.is_video else "Image",
            "caption": post.caption[:200] if post.caption else "No caption",
            "timestamp": datetime.utcnow()
        }

        inserted = posts_col.insert_one(post_data)
        post_id = str(inserted.inserted_id)

        # -------- RETURN FLAT RESPONSE -------- #
        return {
            "message": "Data scraped and saved",
            "_id": post_id,
            "username": profile.username,
            "full_name": profile.full_name,
            "followers": profile.followers,
            "following": profile.followees,
            "total_posts": profile.mediacount,
            "is_verified": profile.is_verified,
            "post_likes": post.likes,
            "post_comments": post.comments,
            "media_type": "Video/Reel" if post.is_video else "Image",
            "caption": post.caption[:200] if post.caption else "No caption",
            "shortcode": shortcode
        }

    except Exception as e:
        return {"error": str(e)}
