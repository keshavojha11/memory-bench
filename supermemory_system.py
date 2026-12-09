# HOW THIS WORKS
# Supermemory with default settings (SDK supermemory, default "dynamic" processing, default "hybrid" search).
# 1. ingest(): sends the chat one day at a time as one document each (id "day-01", "day-02", ...),
#    which is the "one session -> one document" pattern its docs recommend.
# 2. Processing is in the background and the default mode can take many minutes, so we poll every
#    document until status and dreaming_status are both "done". A marker file in state/ prevents re-ingesting.
# 3. retrieve(): default search (hybrid, limit 10); each result is either an extracted memory or a raw chunk.
import os, time
from itertools import groupby
from supermemory import Supermemory
from common import dated, BENCH_ID

NAMESPACE = BENCH_ID
MARKER = "state/supermemory.ingested"

class SupermemorySystem:
    name = "supermemory"

    def __init__(self):
        self.client = Supermemory(api_key=os.environ["SUPERMEMORY_API_KEY"])

    def ingest(self, chat):
        if os.path.exists(MARKER):
            return
        ids = []
        for day, msgs in groupby(chat, key=lambda m: m["day"]):
            doc_id = f"day-{day:02d}"
            self.client.add(NAMESPACE, content="\n".join(dated(m) for m in msgs), id=doc_id)
            ids.append(doc_id)
            time.sleep(1)  # docs suggest about 1 second between requests
        self.wait(ids)
        os.makedirs("state", exist_ok=True)
        open(MARKER, "w").write("done\n")

    def wait(self, ids, max_minutes=60):
        pending, start = set(ids), time.time()
        while pending and time.time() - start < max_minutes * 60:
            for doc_id in sorted(pending):
                s = self.client.documents.get(NAMESPACE, doc_id).system
                if s.status == "failed":
                    raise RuntimeError(f"Supermemory failed to process {doc_id}")
                if s.status == "done" and s.dreaming_status == "done":
                    pending.discard(doc_id)
            print(f"  supermemory: {len(ids) - len(pending)}/{len(ids)} documents processed "
                  f"({(time.time() - start) / 60:.1f} min)", flush=True)
            if pending:
                time.sleep(30)
        if pending:
            raise TimeoutError(f"Still processing after {max_minutes} min: {sorted(pending)}")

    def retrieve(self, question):
        results = self.client.search(NAMESPACE, query=question).results
        return [r.memory or r.chunk for r in results]
