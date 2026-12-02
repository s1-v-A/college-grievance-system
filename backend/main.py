from fastapi import FastAPI

app = FastAPI(title="College Grievance System")


@app.get("/")
def root():
    return {"message": "College Grievance System API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}