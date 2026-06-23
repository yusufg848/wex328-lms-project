import pandas as pd
import os
import sys

# Ensure backend directory is in the sys path so app can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.database import engine, Base, SessionLocal
from app.models.models import Book, User, BorrowTransaction, Reservation

# Create tables
Base.metadata.create_all(bind=engine)

def seed_books():
    print("Loading books data...")
    # Read the dataset
    data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "books.csv")
    df = pd.read_csv(
        data_path,
        sep=';', 
        encoding='latin-1',
        on_bad_lines='skip',
        low_memory=False
    )
    
    # Select relevant columns and clean
    df = df[['ISBN', 'Book-Title', 'Book-Author', 'Year-Of-Publication', 'Publisher', 'Image-URL-S', 'Image-URL-M', 'Image-URL-L']]
    
    # Rename columns to match the SQLAlchemy model
    df.columns = ['isbn', 'title', 'author', 'year_of_publication', 'publisher', 'image_url_s', 'image_url_m', 'image_url_l']
    
    # Drop rows with missing crucial data
    df = df.dropna(subset=['isbn', 'title'])
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['isbn'])

    # Truncate strings to prevent DB errors
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype(str).str.slice(0, 255)

    print(f"Total books to seed: {len(df)}")
    
    db = SessionLocal()
    
    batch_size = 5000
    total_inserted = 0
    
    records = df.to_dict(orient="records")
    
    for i in range(0, len(records), batch_size):
        batch = records[i:i+batch_size]
        
        # Check if they exist to avoid unique constraint violations
        existing_isbns = set([row[0] for row in db.query(Book.isbn).filter(Book.isbn.in_([r['isbn'] for r in batch])).all()])
        
        new_records = [r for r in batch if r['isbn'] not in existing_isbns]
        
        if new_records:
            db.bulk_insert_mappings(Book, new_records)
            db.commit()
            total_inserted += len(new_records)
            print(f"Inserted {total_inserted} books...")
            
    db.close()
    print("Seeding completed!")

if __name__ == "__main__":
    seed_books()
