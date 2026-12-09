# HOW THIS WORKS
# Baseline B = "just stuff the whole chat log in the prompt".
# 1. ingest(): keeps every dated chat message as text. No vectors, no search.
# 2. retrieve(): ignores the question and returns ALL messages (~3K tokens, far below the model's 131K window).
# 3. The answering model sees everything, so nothing can be missed by retrieval;
#    the risk moves to the model: it must pick the newest fact out of a long list.
from common import dated

class BaselineB:
    name = "baseline_b"

    def ingest(self, chat):
        self.texts = [dated(m) for m in chat]

    def retrieve(self, question):
        return self.texts
