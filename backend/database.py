from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import redis

# Use SQLite for testing since Docker is not available in this environment
SQLALCHEMY_DATABASE_URL = "sqlite:///./book_reco.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Mock Redis client for testing environment
class MockRedis:
    def __init__(self):
        self.data = {}
    def get(self, key):
        return self.data.get(key)
    def set(self, key, value):
        self.data[key] = value

try:
    redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    redis_client.ping()
except:
    print("Warning: Redis not available, using MockRedis")
    redis_client = MockRedis()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()