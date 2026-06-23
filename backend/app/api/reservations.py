from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.database import get_db
from app.models.models import Book, User, Reservation
from app.api.dependencies import get_current_user

router = APIRouter()

class ReservationRequest(BaseModel):
    isbn: str

@router.post("/")
def create_reservation(request: ReservationRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    book = db.query(Book).filter(Book.isbn == request.isbn).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
        
    if book.is_available:
        raise HTTPException(status_code=400, detail="Book is available. You can borrow it directly instead of reserving.")
        
    # Check if user already has an active reservation for this book
    existing_reservation = db.query(Reservation).filter(
        Reservation.book_isbn == request.isbn,
        Reservation.user_id == current_user.id,
        Reservation.status == "active"
    ).first()
    
    if existing_reservation:
        raise HTTPException(status_code=400, detail="You already have an active reservation for this book")
        
    reservation = Reservation(
        user_id=current_user.id,
        book_isbn=book.isbn
    )
    
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    
    return {"message": "Reservation created successfully", "reservation_id": reservation.id}

@router.get("/")
def get_my_reservations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reservations = db.query(Reservation).filter(Reservation.user_id == current_user.id).all()
    return reservations
