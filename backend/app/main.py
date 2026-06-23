from fastapi import FastAPI
from app.api import auth, books, transactions, reservations, reports, users

app = FastAPI(title="Library Management System API")

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(books.router, prefix="/api/books", tags=["Books"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["Transactions"])
app.include_router(reservations.router, prefix="/api/reservations", tags=["Reservations"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the Library Management System API"}
