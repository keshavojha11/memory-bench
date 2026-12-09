# HOW THIS WORKS
# Mem0 with default settings (hosted platform, SDK mem0ai).
# 1. ingest(): sends the chat one day at a time (one add call per day) for user USER_ID (= BENCH_ID). Mem0 processes in the
#    background, so after each add we poll its event until it says SUCCEEDED. A marker file in state/
#    records that ingestion finished, and state/mem0.progress lets a crashed run resume without duplicates.
# 2. retrieve(): calls Mem0 search with default settings (10 results) and returns the memory texts
#    Mem0 extracted, e.g. "User moved to London (as of June 12, 2026)", not our raw messages.
import os, time
from itertools import groupby
from mem0 import MemoryClient
from common import dated, BENCH_ID

USER_ID = BENCH_ID
MARKER = "state/mem0.ingested"
PROGRESS = "state/mem0.progress"  # last day fully sent, so a crash can resume without duplicates

class Mem0System:
    name = "mem0"

    def __init__(self):
        self.client = MemoryClient(api_key=os.environ["MEM0_API_KEY"])

    def ingest(self, chat):
        if os.path.exists(MARKER):
            return
        os.makedirs("state", exist_ok=True)
        done = int(open(PROGRESS).read()) if os.path.exists(PROGRESS) else 0
        for day, msgs in groupby(chat, key=lambda m: m["day"]):
            if day <= done:
                continue  # already stored in Mem0 by an earlier, interrupted run
            batch = [{"role": "user", "content": dated(m)} for m in msgs]
            event_id = self.client.add(batch, user_id=USER_ID)["event_id"]
            open(PROGRESS, "w").write(str(day))  # Mem0 has accepted this day; never send it again
            self.wait(event_id, day)
        open(MARKER, "w").write("done\n")

    def wait(self, event_id, day):
        # The SDK has no event method, so we call the documented REST endpoint GET /v1/event/{id}/.
        for _ in range(150):
            try:
                status = self.client.client.get(f"/v1/event/{event_id}/").json().get("status")
            except Exception as e:  # a dropped connection while checking status: just check again
                print(f"  mem0 day {day}: status check failed ({type(e).__name__}), retrying")
                time.sleep(5)
                continue
            if status == "SUCCEEDED":
                print(f"  mem0 day {day}: processed")
                return
            if status == "FAILED":
                raise RuntimeError(f"Mem0 failed to process day {day}")
            time.sleep(2)
        raise TimeoutError(f"Mem0 day {day} not processed after 5 minutes")

    def retrieve(self, question):
        results = self.client.search(question, filters={"user_id": USER_ID})["results"]
        return [r["memory"] for r in results]
