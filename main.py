from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from fastapi.responses import JSONResponse

app = FastAPI()


tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]
class TicketCreate(BaseModel):
    movie_name: str = Field(..., min_length=1)
    room_code: str = Field(..., min_length=1)
    quantity: int = Field(..., ge=1, le=10)

@app.get("/tickets")
def get_tickets():
    return {
        "statusCode": 200,
        "message": "Lấy danh sách vé thành công!",
        "data": tickets_db,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": "/tickets"
    }

@app.post("/tickets", status_code=201)
def create_ticket(ticket: TicketCreate):
    # Kiểm tra trùng lặp
    for t in tickets_db:
        if t["movie_name"] == ticket.movie_name and t["room_code"] == ticket.room_code:
            return {
                "statusCode": 400,
                "message": "Lỗi: Vé xem phim tại phòng chiếu này đã được đặt!",
                "data": None,
                "error": "ERR-CINE-01: Ticket conflict for movie and room combination.",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "path": "/tickets"
            }
    
   
    new_id = max([t["id"] for t in tickets_db], default=0) + 1
    new_ticket = {
        "id": new_id,
        "movie_name": ticket.movie_name,
        "room_code": ticket.room_code,
        "quantity": ticket.quantity,
        "status": "confirmed",
        "created_at": datetime.utcnow().isoformat() + "Z"
    }
    tickets_db.append(new_ticket)
    
    return {
        "statusCode": 201,
        "message": "Đặt vé thành công!",
        "data": new_ticket,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": "/tickets"
    }

@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int):
    target_ticket = next((t for t in tickets_db if t["id"] == ticket_id), None)
    if not target_ticket:
        return JSONResponse(
            status_code=404,
            content={
                "statusCode": 404,
                "message": "Lỗi: Không tìm thấy mã vé yêu cầu!",
                "data": None,
                "error": "ERR-CINE-02: Ticket ID does not exist.",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "path": f"/tickets/{ticket_id}"
            }
        )
    tickets_db.remove(target_ticket)
    return {
        "statusCode": 200,
        "message": "Hủy vé thành công!",
        "data": None,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": f"/tickets/{ticket_id}"
    }