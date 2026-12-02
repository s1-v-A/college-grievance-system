from fastapi import FastAPI

from app.routers.auth import router as auth_router

app = FastAPI(title="College Grievance System")
app.include_router(auth_router)


@app.get("/")
def root():
    return {"message": "College Grievance System API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}