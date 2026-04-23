# Background Job System — Project Plan

## Checklist

# Background Job System — Project Plan

## Checklist

- [x] Implement backend API with FastAPI
  - [x] `POST /jobs` to create a new image processing job
  - [x] `GET /jobs` to list all jobs
  - [x] `GET /jobs/{id}` to fetch job details

- [x] Define database schema using SQLite + SQLAlchemy
  - [x] `jobs` table with fields: `id`, `status`, `result`, `error`, `retry_count`, `created_at`, `updated_at`
  - [x] Default `retry_count` to `0`

- [ ] Integrate Redis + RQ for job queuing
  - [x] Enqueue jobs from the API instead of processing them directly
  - [ ] Ensure worker pulls jobs from Redis queue

- [ ] Implement image processing job type only
  - [ ] Accept `image_url` in job creation payload
  - [ ] Simulate processing with delay or mock image resize
  - [ ] Return a processed image URL or success message as result

- [ ] Build worker logic
  - [ ] Update job status to `running` when processing starts
  - [ ] On success, set status to `success` and save result
  - [ ] On failure, set status to `failed` and save error message

- [ ] Add retry and failure handling
  - [ ] Retry failed jobs up to 3 times
  - [ ] Use exponential backoff for retries
  - [ ] Track `retry_count`

- [ ] Support job tracking and status updates
  - [x] Job states: `pending`, `running`, `success`, `failed`
  - [x] Expose job status in list and detail APIs
  - [ ] Provide real-time tracking via polling from frontend

- [ ] Create simple frontend with React + Vite
  - [ ] Form to submit new image URL jobs
  - [ ] Display job list with status and timestamps
  - [ ] Show single job detail, including result or error

- [ ] Keep UI simple with basic CSS only
  - [ ] No UI framework required
  - [ ] Focus on clarity and usability

- [ ] Add Docker support for backend and local development
  - [x] Place backend runtime and tooling in `backend/`
  - [ ] Use `uv` as the backend server manager inside Docker
  - [ ] Include a `Dockerfile` for the backend app
  - [ ] Optionally include a `docker-compose.yml` to run FastAPI, Redis, and SQLite dev dependencies together

## Notes

- The API must never execute long-running image processing jobs directly.
- All heavy work should go through Redis + RQ worker.
- If file uploads are too complex, simulate the image processing step.
- `uv` belongs in the backend folder as the server runner/deployment manager.
- Docker makes the backend environment reproducible and separates deploy/runtime concerns from the frontend.
