from fastapi import FastAPI, Request
from fastapi.responses import Response, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api import auth_router, user_router, course_router, quiz_router, progress_router, agent_router, chat_router

app = FastAPI(title="E-Learning Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def no_cache_for_static_dev(request: Request, call_next):
    """Prevent browser caching of frontend assets during development."""
    response = await call_next(request)
    path = request.url.path
    if path.endswith((".html", ".js", ".css")) or path == "/":
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse("frontend/assets/favicon.svg", media_type="image/svg+xml")


app.include_router(auth_router.router, prefix="/auth", tags=["auth"])
app.include_router(user_router.router, prefix="/users", tags=["users"])
app.include_router(course_router.router, prefix="/courses", tags=["courses"])
app.include_router(quiz_router.router, prefix="/quiz", tags=["quiz"])
app.include_router(progress_router.router, prefix="/progress", tags=["progress"])
app.include_router(agent_router.router, prefix="/agent", tags=["agent"])
app.include_router(chat_router.router, prefix="/chat", tags=["chat"])

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
