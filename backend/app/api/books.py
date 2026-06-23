from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.db.database import get_db
from app.models.models import Book, User
from app.api.dependencies import get_current_user, require_role

router = APIRouter()

class BookBase(BaseModel):
    title: str
    author: Optional[str] = None
    year_of_publication: Optional[str] = None
    publisher: Optional[str] = None
    image_url_s: Optional[str] = None
    image_url_m: Optional[str] = None
    image_url_l: Optional[str] = None

class BookCreate(BookBase):
    isbn: str

class BookResponse(BookBase):
    isbn: str
    is_available: bool

    class Config:
        from_attributes = True

@router.get("/", response_model=List[BookResponse])
def get_books(skip: int = 0, limit: int = 100, search: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Book)
    if search:
        query = query.filter(
            Book.title.ilike(f"%{search}%") | 
            Book.author.ilike(f"%{search}%") |
            Book.isbn.ilike(f"%{search}%")
        )
    books = query.offset(skip).limit(limit).all()
    return books

@router.get("/{isbn}", response_model=BookResponse)
def get_book(isbn: str, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.isbn == isbn).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@router.post("/", response_model=BookResponse)
def create_book(book: BookCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(["Administrator", "Librarian"]))):
    db_book = db.query(Book).filter(Book.isbn == book.isbn).first()
    if db_book:
        raise HTTPException(status_code=400, detail="Book with this ISBN already exists")
    
    new_book = Book(**book.dict())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

@router.put("/{isbn}", response_model=BookResponse)
def update_book(isbn: str, book_update: BookBase, db: Session = Depends(get_db), current_user: User = Depends(require_role(["Administrator", "Librarian"]))):
    db_book = db.query(Book).filter(Book.isbn == isbn).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    update_data = book_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_book, key, value)
    
    db.commit()
    db.refresh(db_book)
    return db_book

@router.delete("/{isbn}")
def delete_book(isbn: str, db: Session = Depends(get_db), current_user: User = Depends(require_role(["Administrator", "Librarian"]))):
    db_book = db.query(Book).filter(Book.isbn == isbn).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    db.delete(db_book)
    db.commit()
    return {"message": "Book deleted successfully"}
