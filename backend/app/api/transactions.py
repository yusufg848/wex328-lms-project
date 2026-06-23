from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from pydantic import BaseModel
from app.db.database import get_db
from app.models.models import Book, User, BorrowTransaction
from app.api.dependencies import get_current_user

router = APIRouter()

class BorrowRequest(BaseModel):
    isbn: str

@router.post("/borrow")
def borrow_book(request: BorrowRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    book = db.query(Book).filter(Book.isbn == request.isbn).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    if not book.is_available:
        raise HTTPException(status_code=400, detail="Book is currently not available")
    
    book.is_available = False
    
    due_date = datetime.utcnow() + timedelta(days=14) # 14 days borrowing period
    
    transaction = BorrowTransaction(
        user_id=current_user.id,
        book_isbn=book.isbn,
        due_date=due_date
    )
    
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    return {"message": "Book borrowed successfully", "due_date": due_date}

@router.post("/return")
def return_book(request: BorrowRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    transaction = db.query(BorrowTransaction).filter(
        BorrowTransaction.book_isbn == request.isbn,
        BorrowTransaction.user_id == current_user.id,
        BorrowTransaction.status == "borrowed"
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Active borrow transaction not found for this book and user")
    
    transaction.return_date = datetime.utcnow()
    
    # Check if overdue
    if transaction.return_date > transaction.due_date:
        transaction.status = "overdue_returned"
    else:
        transaction.status = "returned"
        
    book = db.query(Book).filter(Book.isbn == request.isbn).first()
    if book:
        book.is_available = True
        
    db.commit()
    
    return {"message": "Book returned successfully", "status": transaction.status}

@router.get("/history")
def get_transaction_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    transactions = db.query(BorrowTransaction).filter(BorrowTransaction.user_id == current_user.id).all()
    return transactions
