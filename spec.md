# Background Job System — Project Specification

## 1. Overview

This project is a full-stack background job processing system.

Users can:

* Submit jobs via a web interface
* Track job status in real time (polling)
* View results or errors

The system processes jobs asynchronously using a queue and worker model.

---

## 2. Objectives

* Demonstrate understanding of async processing
* Show separation between API and worker
* Implement retry and failure handling
* Provide a simple but functional UI

---

## 3. Tech Stack

### Backend

* Python
* FastAPI
* Redis (queue broker)
* RQ (worker system)
* SQLite (database)
* SQLAlchemy (ORM)

### Frontend

* React (Vite)
* Axios (API calls)
* Basic CSS (no UI framework required)

---

## 4. System Architecture

Frontend (React)
→ Backend API (FastAPI)
→ Redis (job queue)
→ Worker (RQ)
→ Database (SQLite)

Key principle:

* API must never execute long-running jobs directly
* All heavy work must go through the queue

---

## 5. Core Features

### 5.1 Job Creation

* User submits a job via UI
* API creates job record in DB
* API enqueues job to Redis queue
* API returns job_id immediately

### 5.2 Job Processing

* Worker pulls job from queue
* Updates status: "running"
* Executes task logic
* On success:

  * status = "success"
  * store result
* On failure:

  * status = "failed"
  * store error message

### 5.3 Job Tracking

* Users can:

  * View all jobs
  * View single job details
* Status values:

  * pending
  * running
  * success
  * failed

### 5.4 Retry Logic

* Failed jobs retry up to 3 times
* Use exponential backoff
* Track retry count

---

## 6. Job Type (Scope Constraint)

Only ONE job type must be implemented:

### Selected: Image Processing Job

Behavior:

* Accept image URL or upload
* Worker simulates processing (or resizes image)
* Returns processed image URL or success message

NOTE:

* If file handling is complex, simulate with delay + mock result

---

## 7. API Specification

### POST /jobs

Create a new job

Request:

```
{
  "image_url": "string"
}
```

Response:

```
{
  "job_id": "string",
  "status": "pending"
}
```

---

### GET /jobs

List all jobs

Response:

```
[
  {
    "id": "string",
    "status": "string",
    "created_at": "datetime"
  }
]
```

---

### GET /jobs/{id}

Get job details

Response:

```
{
  "id": "string",
  "status": "string",
  "result": "string | null",
  "error": "string | null",
  "retry_count": number,
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

---

## 8. Database Schema

Table: jobs

Fields:

* id (string, primary key)
* status (string)
* result (text, nullable)
* error (text, nullable)
* retry_count (integer, default 0)
* created_at (datetime)
* updated_at (datetime)

---

## 9. Worker Behavior

Worker responsibilities:

1. Fetch job from queue
2. Update status → running
3. Execute task
4. Handle:

   * success
   * failure
5. Retry if needed

Example pseudo-flow:

```
set status = running

try:
    result = process()
    set status = success
    save result
except Exception:
    increment retry_count
    if retry_count < 3:
        retry
    else:
        set status = failed
        save error
```

---

## 10. Frontend Requirements

### Pages

#### 1. Create Job Page

* Input: image URL
* Submit button

#### 2. Job List Page

* List all jobs
* Show:

  * ID
  * Status
  * Created time

#### 3. Job Detail Page

* Show:

  * Status
  * Result
  * Error (if failed)
  * Retry count

---

### Behavior

* Poll `/jobs` every 3–5 seconds
* Status should update automatically

---

## 11. Non-Functional Requirements

* API response time < 200ms (excluding job processing)
* Jobs must not block API thread
* System must handle at least 50 queued jobs without failure

---

## 12. Constraints

* Only one worker process required
* No microservices
* No Kubernetes or complex infra
* Keep UI minimal

---

## 13. Optional Enhancements (if time allows)

* Delayed jobs (run after X seconds)
* WebSocket updates instead of polling
* Job cancellation
* Progress percentage tracking

---

## 14. Deliverables

* GitHub repository
* README including:

  * architecture diagram
  * setup instructions
  * explanation of async processing
* Screenshots or demo

---

## 15. Interview Talking Points

Be able to explain:

1. Why background jobs are needed
2. Difference between sync vs async processing
3. Role of Redis in queueing
4. How retries are handled
5. Trade-offs of using RQ vs Celery

---

## 16. Success Criteria

Project is complete if:

* Jobs are processed asynchronously
* Status updates correctly
* Failures retry and are visible
* UI reflects real-time state
* Code is clean and modular

---
