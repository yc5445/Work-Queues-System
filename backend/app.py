from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, String, Text, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
import uuid
import redis
from rq import Queue
import os

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./jobs.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Redis setup
redis_conn = redis.Redis(host='localhost', port=6379, db=0)
queue = Queue(connection=redis_conn)

# Database Model
class Job(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, index=True)
    status = Column(String, default="pending")
    result = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

Base.metadata.create_all(bind=engine)

# Pydantic Models
class JobCreate(BaseModel):
    image_url: str

class JobResponse(BaseModel):
    id: str
    status: str
    created_at: datetime.datetime

class JobDetail(BaseModel):
    id: str
    status: str
    result: str | None
    error: str | None
    retry_count: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

# FastAPI App
app = FastAPI(title="Background Job System API")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/jobs", response_model=dict)
def create_job(job: JobCreate):
    """Create a new image processing job"""
    job_id = str(uuid.uuid4())
    db_job = Job(id=job_id, status="pending")
    db = SessionLocal()
    db.add(db_job)
    db.commit()
    db.refresh(db_job)

    # Enqueue job to Redis (placeholder - worker will process)
    queue.enqueue('worker.process_image', job_id, job.image_url)

    return {"job_id": job_id, "status": "pending"}

@app.get("/jobs", response_model=list[JobResponse])
def list_jobs():
    """List all jobs"""
    db = SessionLocal()
    jobs = db.query(Job).all()
    return [
        JobResponse(
            id=job.id,
            status=job.status,
            created_at=job.created_at
        ) for job in jobs
    ]

@app.get("/jobs/{job_id}", response_model=JobDetail)
def get_job(job_id: str):
    """Get job details"""
    db = SessionLocal()
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobDetail(
        id=job.id,
        status=job.status,
        result=job.result,
        error=job.error,
        retry_count=job.retry_count,
        created_at=job.created_at,
        updated_at=job.updated_at
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)