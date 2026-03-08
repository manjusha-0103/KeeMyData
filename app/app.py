from fastapi import UploadFile, File, Form, HTTPException, Depends, FastAPI
from app.db import Post, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select
from fastapi import HTTPException

from imagekitio import ImageKit
# from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions
# from imagekitio.models import UploadFileRequestOptions

import shutil
import os
import uuid
import tempfile
from pathlib import Path
import asyncio
import traceback
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.users import auth_backend, current_active_user, fastapi_users
from app.schema import PostCreate, PostResponse, UserRead, UserCreate, UserUpdate



@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)
origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(fastapi_users.get_auth_router(auth_backend), prefix= "/auth/jwt", tags = ["auth"])
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate), prefix= "/auth", tags = ["auth"])
app.include_router(fastapi_users.get_reset_password_router(), prefix= "/auth", tags = ["auth"])
app.include_router(fastapi_users.get_verify_router(UserRead), prefix= "/auth", tags = ["auth"])
app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate), prefix= "/users", tags = ["users"])

BASE_DIR = Path(__file__).resolve().parent.parent
MEDIA_DIR = BASE_DIR / "media"

MEDIA_DIR.mkdir(exist_ok=True)

app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")


@app.get("/home")
def home():
    return {"message": "welcome home"}




# @app.post("/upload")
# async def upload_file(
#     file: UploadFile = File(...),
#     caption: str = Form(""),
#     session: AsyncSession = Depends(get_async_session),
# ):
#     temp_file_path = None

#     try:
#         # ------------------------------------------------------------
#         # 1️⃣ Validate file
#         # ------------------------------------------------------------
#         if not file.filename:
#             raise HTTPException(status_code=400, detail="No file uploaded")

#         if not file.content_type:
#             raise HTTPException(status_code=400, detail="Invalid file type")

#         # ------------------------------------------------------------
#         # 2️⃣ Save uploaded file to temp file (NON-BLOCKING)
#         # ------------------------------------------------------------
#         with tempfile.NamedTemporaryFile(
#             delete=False,
#             suffix=os.path.splitext(file.filename)[1]
#         ) as temp_file:
#             temp_file_path = temp_file.name

#             file.file.seek(0)  # IMPORTANT (avoid 0-byte file)

#             await asyncio.to_thread(
#                 shutil.copyfileobj,
#                 file.file,
#                 temp_file
#             )

#         if os.path.getsize(temp_file_path) == 0:
#             raise HTTPException(status_code=400, detail="Uploaded file is empty")

#         # ------------------------------------------------------------
#         # 3️⃣ Upload to ImageKit (SYNC SDK → THREAD)
#         # ------------------------------------------------------------
#         def upload_to_imagekit():
#             with open(temp_file_path, "rb") as f:
#                 return imagekit.files.upload(
#                     file=f,
#                     file_name=file.filename,
#                     options=UploadFileRequestOptions(
#                         use_unique_file_name=True,
#                         tags=["backend-upload"]
#                     )
#                 )

#         upload_result = await asyncio.to_thread(upload_to_imagekit)

#         # Debug (remove later)
#         print("IMAGEKIT STATUS:", upload_result.response_metadata.http_status_code)

#         if upload_result.response_metadata.http_status_code != 200:
#             raise HTTPException(status_code=400, detail="ImageKit upload failed")

#         # ------------------------------------------------------------
#         # 4️⃣ Save to DB
#         # ------------------------------------------------------------
#         post = Post(
#             caption=caption,
#             url=upload_result.url,
#             file_type="video" if file.content_type.startswith("video/") else "image",
#             file_name=upload_result.name,
#         )

#         session.add(post)
#         await session.commit()
#         await session.refresh(post)

#         return post

#     except Exception as e:
#         traceback.print_exc()  # 👈 ALWAYS keep this while debugging
#         raise HTTPException(status_code=500, detail=str(e))

#     finally:
#         # ------------------------------------------------------------
#         # 5️⃣ Cleanup (WINDOWS SAFE)
#         # ------------------------------------------------------------
#         if temp_file_path and os.path.exists(temp_file_path):
#             try:
#                 os.unlink(temp_file_path)
#             except PermissionError:
#                 pass

#         file.file.close()

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_async_session),
):
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file uploaded")

        # Create media directory if not exists
        media_dir = Path("media")
        media_dir.mkdir(exist_ok=True)

        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = media_dir / unique_filename

        # Save file (non-blocking)
        with open(file_path, "wb") as buffer:
            await asyncio.to_thread(shutil.copyfileobj, file.file, buffer)

        if os.path.getsize(file_path) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")

        # Create local file URL
        file_url = f"/media/{unique_filename}"

        # Save to DB
        post = Post(
            caption=caption,
            url=file_url,
            file_type="video" if file.content_type.startswith("video/") else "image",
            file_name=unique_filename,
        )

        session.add(post)
        await session.commit()
        await session.refresh(post)

        return post

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        file.file.close()




@app.get("/feed")
async def get_feed(
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(Post).order_by(Post.created_at.desc())
    )

    posts = result.scalars().all()

    posts_data = [
        {
            "id": post.id,
            "caption": post.caption,
            "url": post.url,
            "file_type": post.file_type,
            "file_name": post.file_name,
            "created_at": post.created_at.isoformat(),
            "likes_count": post.likes_count
        }
        for post in posts
    ]

    return {"posts": posts_data}

# app.delete("post_delete/{post_id}")
@app.delete("/post_delete/{post_id}")
async def delete_post(
    post_id: str,
    session: AsyncSession = Depends(get_async_session)
):
    try:
        result = await session.execute(
            select(Post).where(Post.id == post_id)
        )

        post = result.scalars().first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        await session.delete(post)
        await session.commit()

        return {"success": True}

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/like/{post_id}")
async def like_post(post_id: str, session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(
        select(Post).where(Post.id == post_id)
    )
    post = result.scalars().first()

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    post.likes_count += 1
    await session.commit()

    return {"likes_count": post.likes_count}


