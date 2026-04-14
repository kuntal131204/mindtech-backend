from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
import shutil
import os
import uuid

app = FastAPI()

# =========================
# ✅ CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# ✅ DB CONNECTION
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
        print("DB ERROR:", e)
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

    try:
        # unique names
        video_name = str(uuid.uuid4()) + "_" + file.filename
        thumb_name = str(uuid.uuid4()) + "_" + thumbnail.filename

        video_path = f"{UPLOAD_DIR}/{video_name}"
        thumb_path = f"{UPLOAD_DIR}/{thumb_name}"

        # SAVE VIDEO
        with open(video_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # SAVE THUMBNAIL
        with open(thumb_path, "wb") as buffer:
            shutil.copyfileobj(thumbnail.file, buffer)

        # INSERT INTO DB
        cursor.execute(
            "INSERT INTO videos (title, subject, filepath, thumbnail) VALUES (%s, %s, %s, %s)",
            (title, subject, video_path, thumb_path)
        )
        db.commit()

        return {
            "message": "Upload success",
            "video": video_path
        }

    except Exception as e:
        print("UPLOAD ERROR:", e)
        return {"error": str(e)}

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

    return {"message": "Deleted"}

# =========================
# 🚀 ROOT
# =========================
@app.get("/")
def home():
    return {"message": "Backend Running 🚀"}