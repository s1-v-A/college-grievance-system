from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.departments import router as departments_router
from app.routers.grievances import router as grievances_router
from app.routers.admin_tickets import router as admin_tickets_router
from app.routers.public_tracking import router as public_tracking_router
from app.routers.public_departments import router as public_departments_router
from app.core.config import settings
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="College Grievance System")
app.include_router(auth_router)
app.include_router(departments_router)
app.include_router(grievances_router)
app.include_router(admin_tickets_router)
app.include_router(public_tracking_router)
app.include_router(public_departments_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "College Grievance System API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}