import pandas as pd
from sqlalchemy import create_engine
import uuid
import random

DB_URL = "postgresql://user:password@127.0.0.1:5432/book_reco"
engine = create_engine(DB_URL)

def seed_mock_data():
    # 1. Create mock books
    books_data = []
    for i in range(50):
        books_data.append({
            'id': str(uuid.uuid4()),
            'title': f'Book {i}',
            'author': f'Author {i%10}',
            'categories': random.choice(['Fiction', 'Science', 'History'])
        })
    df_books = pd.DataFrame(books_data)
    df_books.to_sql('books', engine, if_exists='append', index=False)
    print("Seeded books")
    
    # 2. Create mock users
    users_data = []
    for i in range(20):
        users_data.append({
            'id': str(uuid.uuid4()),
            'username': f'user{i}',
            'password_hash': 'hash'
        })
    df_users = pd.DataFrame(users_data)
    df_users.to_sql('users', engine, if_exists='append', index=False)
    print("Seeded users")
    
    # 3. Create mock behaviors
    behaviors_data = []
    for i in range(200):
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
