import pandas as pd
from sqlalchemy import create_engine
import uuid
import random
import requests
import json
from sqlalchemy import text

DB_URL = "postgresql://user:password@127.0.0.1:5432/book_reco"
engine = create_engine(DB_URL)

def fetch_real_books():
    """Fetch real books from Google Books API"""
    queries = ['subject:fiction', 'subject:science', 'subject:history', 'subject:philosophy', 'subject:technology']
    books_data = []
    
    print("Fetching real book data from Google Books API...")
    for query in queries:
        try:
            response = requests.get(f'https://www.googleapis.com/books/v1/volumes?q={query}&maxResults=15', timeout=10)
            if response.status_code == 200:
                data = response.json()
                for item in data.get('items', []):
                    info = item.get('volumeInfo', {})
                    if 'title' in info and 'authors' in info:
                        books_data.append({
                            'id': str(uuid.uuid4()),
                            'title': info.get('title'),
                            'author': info.get('authors', ['Unknown'])[0],
                            'categories': info.get('categories', ['Uncategorized'])[0],
                            'description': info.get('description', '')[:500] if info.get('description') else ''
                        })
        except Exception as e:
            print(f"Error fetching {query}: {e}")
    
    # Fallback to hardcoded classics if API fails or returns too few
    if len(books_data) < 20:
        print("API returned too few results, using fallback real data...")
        fallback_books = [
            ("The Great Gatsby", "F. Scott Fitzgerald", "Fiction"),
            ("To Kill a Mockingbird", "Harper Lee", "Fiction"),
            ("1984", "George Orwell", "Fiction"),
            ("Pride and Prejudice", "Jane Austen", "Fiction"),
            ("Sapiens: A Brief History of Humankind", "Yuval Noah Harari", "History"),
            ("A Brief History of Time", "Stephen Hawking", "Science"),
            ("The Selfish Gene", "Richard Dawkins", "Science"),
            ("Thinking, Fast and Slow", "Daniel Kahneman", "Science"),
            ("The Design of Everyday Things", "Don Norman", "Technology"),
            ("Clean Code", "Robert C. Martin", "Technology"),
            ("Meditations", "Marcus Aurelius", "Philosophy"),
            ("Beyond Good and Evil", "Friedrich Nietzsche", "Philosophy"),
            ("Dune", "Frank Herbert", "Fiction"),
            ("Foundation", "Isaac Asimov", "Fiction"),
            ("Neuromancer", "William Gibson", "Fiction"),
        ]
        for title, author, cat in fallback_books:
            books_data.append({
                'id': str(uuid.uuid4()),
                'title': title,
                'author': author,
                'categories': cat,
                'description': ''
            })
            
    # Ensure unique titles
    unique_books = []
    seen_titles = set()
    for book in books_data:
        if book['title'] not in seen_titles:
            seen_titles.add(book['title'])
            unique_books.append(book)
            
    return unique_books[:50]

def seed_mock_data():
    # 0. Clear existing tables to avoid duplicate noise in MVP
    with engine.connect() as con:
        try:
            # Need text() for raw SQL execution in SQLAlchemy 2.0
            con.execute(text("TRUNCATE TABLE user_behaviors CASCADE"))
            con.execute(text("TRUNCATE TABLE books CASCADE"))
            con.execute(text("TRUNCATE TABLE users CASCADE"))
            con.commit()
            print("Cleared existing data.")
        except Exception as e:
            print("Warning: could not clear data:", e)

    # 1. Create real books
    books_data = fetch_real_books()
    df_books = pd.DataFrame(books_data)
    df_books.to_sql('books', engine, if_exists='append', index=False)
    print(f"Seeded {len(books_data)} real books")
    
    # 2. Create mock users
    users_data = []
    for i in range(20):
        users_data.append({
            'id': str(uuid.uuid4()),
            'username': f'user{i}_{uuid.uuid4().hex[:4]}', # Ensure uniqueness
            'password_hash': 'hash'
        })
    df_users = pd.DataFrame(users_data)
    df_users.to_sql('users', engine, if_exists='append', index=False)
    print("Seeded users")
    
    # 3. Create mock behaviors
    behaviors_data = []
    for i in range(300):
        behaviors_data.append({
            'id': str(uuid.uuid4()),
            'user_id': random.choice(users_data)['id'],
            'book_id': random.choice(books_data)['id'],
            'action_type': random.choice(['view', 'favor', 'rate']),
            'action_weight': random.choice([1.0, 3.0, 5.0])
        })
    df_behaviors = pd.DataFrame(behaviors_data)
    df_behaviors.to_sql('user_behaviors', engine, if_exists='append', index=False)
    print("Seeded behaviors")

if __name__ == "__main__":
    seed_mock_data()