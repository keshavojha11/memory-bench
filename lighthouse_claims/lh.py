# HOW THIS WORKS
# Python client for lighthouse_node/bridge.mjs (Lighthouse Memory SDK 0.4.1, BatchedEngine, embedder 'local'
# = all-MiniLM-L6-v2 hybrid search, flushEvery 10, local-fs storage). One Bridge = one "machine":
#   data_dir    = that machine's local index
#   storage_dir = shared folder standing in for the network (IPFS/Filecoin), where flushed batches and
#                 snapshots live. A second Bridge with a NEW data_dir and the SAME storage_dir = a new machine.
import json, os, subprocess
from pathlib import Path

BRIDGE = Path(__file__).resolve().parent.parent / "lighthouse_node" / "bridge.mjs"
NAMESPACE = "andy-claims"


class Bridge:
    def __init__(self, data_dir, storage_dir):
        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(storage_dir, exist_ok=True)
        self.proc = subprocess.Popen(
            ["node", str(BRIDGE), os.path.abspath(data_dir), NAMESPACE, os.path.abspath(storage_dir)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, cwd=BRIDGE.parent)
        assert json.loads(self.proc.stdout.readline()).get("ready"), "bridge failed to start"

    def call(self, **cmd):
        self.proc.stdin.write(json.dumps(cmd) + "\n")
        self.proc.stdin.flush()
        reply = json.loads(self.proc.stdout.readline())
        if not reply["ok"]:
            raise RuntimeError(f"lighthouse {cmd['op']}: {reply['error']}")
        return reply["result"]

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=30)
