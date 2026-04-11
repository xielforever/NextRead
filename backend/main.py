from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import engine, get_db, redis_client
import models
import schemas
import uuid
import json
from collections import Counter

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Book Recommendation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/v1/behaviors")
def record_behavior(behavior: schemas.BehaviorCreate, user_id: str, db: Session = Depends(get_db)):
    db_behavior = models.UserBehavior(
        user_id=user_id,
        book_id=behavior.book_id,
        action_type=behavior.action_type,
        action_weight=behavior.action_weight
    )
    db.add(db_behavior)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        pass
    return {"status": "recorded"}

@app.get("/api/v1/recommendations")
def get_recommendations(user_id: str, db: Session = Depends(get_db)):
    recommendation_source = "popularity"
    books = []
    
    try:
        cached_recos = redis_client.get(f"reco:user:{user_id}")
        if cached_recos:
            book_ids = json.loads(cached_recos)
            books = db.query(models.Book).filter(models.Book.id.in_(book_ids)).all()
            if books:
                recommendation_source = "collaborative_filtering"
    except Exception as e:
        print(f"Redis error: {e}")
    
    if not books:
        books = db.query(models.Book).limit(10).all()
        
    # Analyze the categories of the recommended books for the demo feature
    categories = [book.categories for book in books if book.categories]
    category_counts = Counter(categories)
    top_categories = [cat for cat, count in category_counts.most_common(2)]
    
    return {
        "source": recommendation_source,
        "top_categories": top_categories,
        "books": books
    }