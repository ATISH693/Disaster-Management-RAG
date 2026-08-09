from sentence_transformers import SentenceTransformer
from sentence_transformers import CrossEncoder

model_name = "BAAI/bge-small-en-v1.5"

model = SentenceTransformer(model_name_or_path = "BAAI/bge-small-en-v1.5")

# Save locally
model.save("/app/models/bge-small-en-v1.5")

reranker = CrossEncoder(model_name_or_path = "cross-encoder/ms-marco-MiniLM-L-6-v2")

# Save locally
reranker.save("/app/models/ms-marco-MiniLM-L-6-v2")

print("Models downloaded and saved successfully!")