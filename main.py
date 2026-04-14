from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
import shutil
import os

app = FastAPI()

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# 🚀 SAFE DB CONNECTION
# =========================
def get_db():
    try:
        db = mysql.connector.connect(
            host=os.getenv("MYSQLHOST"),
            user=os.getenv("MYSQLUSER"),
            password=os.getenv("MYSQLPASSWORD"),
            database=os.getenv("MYSQLDATABASE"),
            port=int(os.getenv("MYSQLPORT"))
        )
        return db, db.cursor(dictionary=True)
    except Exception as e:
        print("DB CONNECTION ERROR:", e)
        return None, None


# =========================
# 📁 TEMP STORAGE
# =========================
UPLOAD_DIR = "/tmp"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# =========================
# 🚀 GET VIDEOS
# =========================
@app.get("/videos")
def get_videos():
    db, cursor = get_db()

    if not db:
        return []

    cursor.execute("SELECT * FROM videos")
    return cursor.fetchall()


# =========================
# 🚀 UPLOAD VIDEO
# =========================
@app.post("/upload")
async def upload_video(
    title: str = Form(...),
    subject: str = Form(...),
    file: UploadFile = File(...),
    thumbnail: UploadFile = File(...)
):
    db, cursor = get_db()

    if not db:
        return {"error": "Database connection failed"}

    video_path = f"{UPLOAD_DIR}/{file.filename}"
    thumb_path = f"{UPLOAD_DIR}/{thumbnail.filename}"

    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    with open(thumb_path, "wb") as buffer:
        shutil.copyfileobj(thumbnail.file, buffer)

    cursor.execute(
        "INSERT INTO videos (title, subject, filepath, thumbnail) VALUES (%s, %s, %s, %s)",
        (title, subject, video_path, thumb_path)
    )
    db.commit()

    return {"message": "Uploaded successfully"}


# =========================
# 🚀 DELETE VIDEO
# =========================
@app.delete("/delete/{video_id}")
def delete_video(video_id: int):
    db, cursor = get_db()

    if not db:
        return {"error": "Database connection failed"}

    cursor.execute("DELETE FROM videos WHERE id = %s", (video_id,))
    db.commit()

    return {"message": "Deleted successfully"}


# =========================
# 🚀 ROOT
# =========================
@app.get("/")
def home():
    return {"message": "Backend Running 🚀"}