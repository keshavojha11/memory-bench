# HOW THIS WORKS
# Baseline A = plain vector search, built by us, no memory "smarts".
# 1. ingest(): turns every dated chat message into a vector (1,536 numbers) and keeps them in a list.
# 2. retrieve(): turns the question into a vector, scores every message by cosine similarity,
#    and returns the TOP_K most similar messages as raw text (dates included, nothing summarised or updated).
# 3. It never knows which fact is newer; that is left to the answering model and the date in the text.
import math
from common import router, EMBED_MODEL, TOP_K, dated

def embed(texts):
    vectors = []
    for i in range(0, len(texts), 100):  # batches of 100, so a 1,000-message chat is never one huge request
        r = router.embeddings.create(model=EMBED_MODEL, input=texts[i:i + 100])
        vectors += [d.embedding for d in r.data]
    return vectors

def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

class BaselineA:
    name = "baseline_a"

    def ingest(self, chat):
        self.texts = [dated(m) for m in chat]
        self.vectors = embed(self.texts)

    def retrieve(self, question):
        q = embed([question])[0]
        ranked = sorted(zip(self.texts, self.vectors), key=lambda tv: similarity(q, tv[1]), reverse=True)
        return [text for text, _ in ranked[:TOP_K]]
