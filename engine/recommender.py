import pandas as pd
import redis
import json
from sqlalchemy import create_engine
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.database import redis_client

DB_URL = "postgresql://user:password@127.0.0.1:5432/book_reco"
engine = create_engine(DB_URL)

def run_batch_recommendations():
    query = "SELECT user_id, book_id, action_weight FROM user_behaviors"
    df = pd.read_sql(query, engine)
    
    if df.empty:
        print("No behavior data.")
        return

    df_grouped = df.groupby(['user_id', 'book_id'])['action_weight'].sum().reset_index()
    user_item_matrix = df_grouped.pivot(index='user_id', columns='book_id', values='action_weight').fillna(0)
    
    from sklearn.metrics.pairwise import cosine_similarity
    item_sim = cosine_similarity(user_item_matrix.T)
    item_sim_df = pd.DataFrame(item_sim, index=user_item_matrix.columns, columns=user_item_matrix.columns)
    
    for user_id in user_item_matrix.index:
        user_ratings = user_item_matrix.loc[user_id]
        interacted = user_ratings[user_ratings > 0].index
        scores = item_sim_df.dot(user_ratings)
        scores = scores.drop(interacted, errors='ignore')
        
        top_items = scores.sort_values(ascending=False).head(10).index.tolist()
        
        try:
            redis_client.set(f"reco:user:{str(user_id)}", json.dumps([str(x) for x in top_items]))
            print(f"Updated cache for user {user_id}")
        except Exception as e:
            print(f"Failed to update cache for user {user_id}: {e}")

if __name__ == "__main__":
    run_batch_recommendations()
