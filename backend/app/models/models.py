from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="Student") # Administrator, Librarian, Student
    is_active = Column(Boolean, default=True)

    borrow_transactions = relationship("BorrowTransaction", back_populates="user")
    reservations = relationship("Reservation", back_populates="user")

class Book(Base):
    __tablename__ = "books"

    isbn = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String)
    year_of_publication = Column(String)
    publisher = Column(String)
    image_url_s = Column(String)
    image_url_m = Column(String)
    image_url_l = Column(String)
    is_available = Column(Boolean, default=True)

    transactions = relationship("BorrowTransaction", back_populates="book")
    reservations = relationship("Reservation", back_populates="book")

class BorrowTransaction(Base):
    __tablename__ = "borrow_transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    book_isbn = Column(String, ForeignKey("books.isbn"))
    borrow_date = Column(DateTime, default=datetime.utcnow)
    due_date = Column(DateTime, nullable=False)
    return_date = Column(DateTime, nullable=True)
    status = Column(String, default="borrowed") # borrowed, returned, overdue

    user = relationship("User", back_populates="borrow_transactions")
    book = relationship("Book", back_populates="transactions")

class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    book_isbn = Column(String, ForeignKey("books.isbn"))
    reservation_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="active") # active, fulfilled, cancelled

    user = relationship("User", back_populates="reservations")
    book = relationship("Book", back_populates="reservations")
