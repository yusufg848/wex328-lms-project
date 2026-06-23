from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.database import get_db
from app.models.models import Book, User, BorrowTransaction
from app.api.dependencies import require_role
from datetime import datetime
from typing import List

router = APIRouter()

@router.get("/most-borrowed")
def get_most_borrowed(db: Session = Depends(get_db), current_user: User = Depends(require_role(["Administrator", "Librarian"]))):
    results = db.query(
        BorrowTransaction.book_isbn,
        Book.title,
        func.count(BorrowTransaction.id).label("borrow_count")
    ).join(Book, Book.isbn == BorrowTransaction.book_isbn).group_by(BorrowTransaction.book_isbn, Book.title).order_by(func.count(BorrowTransaction.id).desc()).limit(10).all()
    
    return [{"isbn": r.book_isbn, "title": r.title, "borrows": r.borrow_count} for r in results]

@router.get("/active-users")
def get_active_users(db: Session = Depends(get_db), current_user: User = Depends(require_role(["Administrator", "Librarian"]))):
    results = db.query(
        BorrowTransaction.user_id,
        User.username,
        func.count(BorrowTransaction.id).label("transaction_count")
    ).join(User, User.id == BorrowTransaction.user_id).group_by(BorrowTransaction.user_id, User.username).order_by(func.count(BorrowTransaction.id).desc()).limit(10).all()
    
    return [{"user_id": r.user_id, "username": r.username, "transactions": r.transaction_count} for r in results]

@router.get("/overdue-books")
def get_overdue_books(db: Session = Depends(get_db), current_user: User = Depends(require_role(["Administrator", "Librarian"]))):
    now = datetime.utcnow()
    results = db.query(BorrowTransaction, Book.title, User.username).join(Book, Book.isbn == BorrowTransaction.book_isbn).join(User, User.id == BorrowTransaction.user_id).filter(
        BorrowTransaction.status == "borrowed",
        BorrowTransaction.due_date < now
    ).all()
    
    return [
        {
            "transaction_id": r.BorrowTransaction.id,
            "book_title": r.title,
            "username": r.username,
            "due_date": r.BorrowTransaction.due_date
        } for r in results
    ]

@router.get("/currently-borrowed")
def get_currently_borrowed(db: Session = Depends(get_db), current_user: User = Depends(require_role(["Administrator", "Librarian"]))):
    results = db.query(BorrowTransaction, Book.title, User.username).join(Book, Book.isbn == BorrowTransaction.book_isbn).join(User, User.id == BorrowTransaction.user_id).filter(
        BorrowTransaction.status == "borrowed"
    ).all()
    
    return [
        {
            "transaction_id": r.BorrowTransaction.id,
            "book_title": r.title,
            "username": r.username,
            "borrow_date": r.BorrowTransaction.borrow_date,
            "due_date": r.BorrowTransaction.due_date
        } for r in results
    ]

@router.get("/monthly-stats")
def get_monthly_stats(db: Session = Depends(get_db), current_user: User = Depends(require_role(["Administrator", "Librarian"]))):
    # Group by year and month (YYYY-MM format)
    results = db.query(
        func.to_char(BorrowTransaction.borrow_date, 'YYYY-MM').label('month'),
        func.count(BorrowTransaction.id).label('count')
    ).group_by(
        func.to_char(BorrowTransaction.borrow_date, 'YYYY-MM')
    ).order_by(
        func.to_char(BorrowTransaction.borrow_date, 'YYYY-MM')
    ).all()
    
    return [{"month": r.month, "count": r.count} for r in results]

