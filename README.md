# Clinic Booking API

FastAPI + PostgreSQL + SQLAlchemy + Alembic backend for a small clinic appointment booking system.

## Features

- Doctor management
- Patient management
- Doctor availability
- Appointment booking
- Double booking protection at the database level
- Appointment cancellation
- Appointment rescheduling
- Patient appointment history
- Docker Compose development environment
- Alembic migrations
- OpenAPI / Swagger documentation

## Run

```bash
docker compose up --build
```

The API will be available at:

```text
http://localhost:8000
```

Swagger:

```text
http://localhost:8000/docs
```

OpenAPI:

```text
http://localhost:8000/openapi.json
```

Health:

```text
http://localhost:8000/health
```

## Reset the database

For a completely clean development database:

```bash
docker compose down -v
docker compose up --build
```

## Useful migration commands

```bash
docker compose run --rm app alembic current
docker compose run --rm app alembic history
docker compose run --rm app alembic upgrade head
```

## API flow

### Create doctor

```bash
curl -X POST http://localhost:8000/doctors \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Dr John Doe",
    "specialty": "General Medicine",
    "work_start": "09:00:00",
    "work_end": "17:00:00"
  }'
```

### Create patient

```bash
curl -X POST http://localhost:8000/patients \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Jane Smith",
    "contact_email": "jane@example.com"
  }'
```

Copy the returned IDs.

### Check availability

```bash
curl "http://localhost:8000/doctors/DOCTOR_ID/availability?date=2026-08-18"
```

Slots are generated in 30 minute intervals.

### Book appointment

```bash
curl -X POST http://localhost:8000/appointments \
  -H "Content-Type: application/json" \
  -d '{
    "doctor_id": "DOCTOR_ID",
    "patient_id": "PATIENT_ID",
    "slot_time": "2026-08-18T10:00:00+00:00"
  }'
```

### List patient appointments

```bash
curl "http://localhost:8000/patients/PATIENT_ID/appointments"
```

### Cancel

```bash
curl -X PATCH \
  http://localhost:8000/appointments/APPOINTMENT_ID/cancel \
  -H "Content-Type: application/json" \
  -d '{
    "reason": "Patient unavailable"
  }'
```

### Reschedule

```bash
curl -X PATCH \
  http://localhost:8000/appointments/APPOINTMENT_ID/reschedule \
  -H "Content-Type: application/json" \
  -d '{
    "new_slot_time": "2026-08-18T14:00:00+00:00"
  }'
```

## Double booking protection

The migration creates:

```sql
CREATE UNIQUE INDEX uq_doctor_slot_active
ON appointments (doctor_id, slot_time)
WHERE status = 'booked';
```

This is the final concurrency guarantee. Two concurrent requests cannot successfully create active appointments for the same doctor and slot.

A cancelled appointment does not prevent the slot from being booked again.

## Project structure

```text
app/
├── api/routes/
├── core/
├── models/
├── schemas/
└── services/

migrations/
├── env.py
└── versions/

tests/
```
