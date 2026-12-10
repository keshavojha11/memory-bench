# HOW THIS WORKS
# Lighthouse Memory (SDK @lighthouse-ai/* 0.4.1), run locally through lighthouse_node/bridge.mjs.
# Settings = the hosted service's defaults (as its memory_status reported them for this account): engine "batched",
# embedder local:Xenova/all-MiniLM-L6-v2 (hybrid 0.7 x cosine + 0.3 x keyword), flushEvery 10.
# One change: storage is a local folder ("local-fs") instead of Lighthouse IPFS + Filecoin, because the account's
# Storage trial refused uploads ("Trial expired"). Storage holds the backup copy only; search runs on the index,
# so retrieval should be the same. (The SDK's own default embedder is keyword-only; we use the hosted default.)
# 1. ingest(): one memory per day via remember() (the "one session -> one document" pattern used for Supermemory
#    and Mem0), then flush(). Store lives in state/lighthouse-<BENCH_ID>; a marker file prevents re-ingesting.
# 2. retrieve(): recall(question) with the default limit (5). LighthouseK10System asks for 10, the number every
#    other system got. Both read the same store.
import json, os, subprocess
from itertools import groupby
from pathlib import Path
from common import dated, BENCH_ID

BRIDGE = Path(__file__).parent / "lighthouse_node" / "bridge.mjs"
DATA = f"state/lighthouse-{BENCH_ID}"
MARKER = "state/lighthouse.ingested"


class LighthouseSystem:
    name = "lighthouse"
    limit = None  # None = SDK/service default (5)

    def __init__(self):
        os.makedirs(DATA, exist_ok=True)
        self.proc = subprocess.Popen(["node", str(BRIDGE), os.path.abspath(DATA), BENCH_ID],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                     cwd=BRIDGE.parent)
        assert json.loads(self.proc.stdout.readline()).get("ready"), "lighthouse bridge failed to start"

    def call(self, **cmd):
        self.proc.stdin.write(json.dumps(cmd) + "\n")
        self.proc.stdin.flush()
        reply = json.loads(self.proc.stdout.readline())
        if not reply["ok"]:
            raise RuntimeError(f"lighthouse {cmd['op']}: {reply['error']}")
        return reply["result"]

    def ingest(self, chat):
        if os.path.exists(MARKER):
            return
        assert self.call(op="status")["memories"] == 0, f"{DATA} is not empty"
        days = 0
        for day, msgs in groupby(chat, key=lambda m: m["day"]):
            self.call(op="remember", content="\n".join(dated(m) for m in msgs))
            days += 1
        print(f"  lighthouse: flush {self.call(op='flush')}", flush=True)
        status = self.call(op="status")
        assert status["memories"] == days and status["pendingMemories"] == 0, status
        assert status["embeddings"].startswith("local:"), status  # semantic search really active
        print(f"  lighthouse: {days} memories stored, embeddings {status['embeddings']}", flush=True)
        open(MARKER, "w").write("done\n")

    def retrieve(self, question):
        cmd = {"op": "recall", "query": question}
        if self.limit:
            cmd["limit"] = self.limit
        return [m["content"] for m in self.call(**cmd)]


class LighthouseK10System(LighthouseSystem):
    name = "lighthouse_k10"
    limit = 10
