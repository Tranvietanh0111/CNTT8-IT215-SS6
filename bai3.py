from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101",
        "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102",
        "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103",
        "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]


class RoomStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    IN_USE = "IN_USE"
    MAINTENANCE = "MAINTENANCE"


class BookingSlot(str, Enum):
    MORNING = "MORNING"
    AFTERNOON = "AFTERNOON"
    EVENING = "EVENING"


class RoomBase(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: RoomStatus


class RoomCreate(RoomBase):
    pass


class RoomUpdate(RoomBase):
    pass


class BookingCreate(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str = Field(..., min_length=10, max_length=10)
    slot: BookingSlot


@app.post("/rooms", status_code=status.HTTP_201_CREATED)
def create_room(room: RoomCreate):
    for r in rooms:
        if r["code"].lower() == room.code.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room code already exists"
            )

    new_id = max([r["id"] for r in rooms], default=0) + 1

    new_room = {
        "id": new_id,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status.value
    }
    rooms.append(new_room)

    return {"message": "Room created successfully", "data": new_room}


@app.get("/rooms")
def get_rooms(
    keyword: Optional[str] = Query(None),
    status: Optional[RoomStatus] = Query(None),
    min_capacity: Optional[int] = Query(None)
):
    filtered_rooms = rooms

    if keyword:
        kw_lower = keyword.lower()
        filtered_rooms = [
            r for r in filtered_rooms
            if kw_lower in r["name"].lower() or kw_lower in r["code"].lower()
        ]

    if status is not None:
        filtered_rooms = [
            r for r in filtered_rooms if r["status"] == status.value]

    if min_capacity is not None:
        filtered_rooms = [
            r for r in filtered_rooms if r["capacity"] >= min_capacity]

    return {"data": filtered_rooms, "total": len(filtered_rooms)}


@app.get("/rooms/{room_id}")
def get_room_detail(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            return {"data": r}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Room not found"
    )


@app.put("/rooms/{room_id}")
def update_room(room_id: int, room_update: RoomUpdate):
    target_room = None
    target_index = -1

    for i, r in enumerate(rooms):
        if r["id"] == room_id:
            target_room = r
            target_index = i
            break

    if target_room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    for r in rooms:
        if r["code"].lower() == room_update.code.lower() and r["id"] != room_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room code already exists in another room"
            )

    updated_data = room_update.model_dump()
    updated_data["id"] = room_id
    updated_data["status"] = updated_data["status"].value

    rooms[target_index] = updated_data

    return {"message": "Room updated successfully", "data": updated_data}


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    for i, r in enumerate(rooms):
        if r["id"] == room_id:
            deleted_room = rooms.pop(i)
            return {"message": "Room deleted successfully", "data": deleted_room}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Room not found"
    )


@app.post("/room-bookings", status_code=status.HTTP_201_CREATED)
def create_room_booking(booking: BookingCreate):
    target_room = None

    for r in rooms:
        if r["id"] == booking.room_id:
            target_room = r
            break

    if target_room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )

    if target_room["status"] != RoomStatus.AVAILABLE.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room is not AVAILABLE"
        )

    if booking.student_count > target_room["capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student count exceeds room capacity"
        )

    for b in room_bookings:
        if b["room_id"] == booking.room_id and b["date"] == booking.date and b["slot"] == booking.slot.value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room is already booked for this date and slot"
            )

    new_id = max([b["id"] for b in room_bookings], default=0) + 1

    new_booking = {
        "id": new_id,
        "room_id": booking.room_id,
        "class_name": booking.class_name,
        "student_count": booking.student_count,
        "date": booking.date,
        "slot": booking.slot.value
    }

    room_bookings.append(new_booking)

    return {"message": "Booking created successfully", "data": new_booking}


@app.get("/room-bookings")
def get_room_bookings():
    return {"data": room_bookings, "total": len(room_bookings)}
