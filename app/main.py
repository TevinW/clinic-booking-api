import logging

from fastapi import FastAPI

from app.api.routes import appointments, doctors, health, patients

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)

logger = logging.getLogger("clinic_booking")

app = FastAPI(
    title="Clinic Booking API",
    description="Backend for a small clinic's appointment booking system.",
    version="1.0.0",
)

app.include_router(health.router)
app.include_router(doctors.router)
app.include_router(patients.router)
app.include_router(appointments.router)


@app.on_event("startup")
async def startup_event() -> None:
    logger.info("Clinic Booking API starting up")
