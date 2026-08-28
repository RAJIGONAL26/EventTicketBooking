from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import events
from app.routers import seats
from app.routers import bookings
from app.routers import payments


app = FastAPI(
    title="Event Ticket Booking API",
    description="Microservice for events, seats, ticket bookings and payments",
    version="1.0.0"
)


# Allow payment.html to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(events.router)
app.include_router(seats.router)
app.include_router(bookings.router)
app.include_router(payments.router)


@app.get("/")
def home():
    return {
        "message": "Event Ticket Booking API is running"
    }