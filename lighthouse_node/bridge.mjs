// HOW THIS WORKS
// Long-running bridge between the Python benchmark and the Lighthouse Memory SDK (@lighthouse-ai/* 0.4.x).
// Setup = the hosted service's defaults, run locally: BatchedEngine, embedder 'local' (all-MiniLM-L6-v2,
// hybrid 0.7 x cosine + 0.3 x keyword), flushEvery 10; storage 'local-fs' (a folder) instead of IPFS/Filecoin.
// Reads one JSON command per line on stdin, writes one JSON reply per line on stdout:
//   {"op":"remember","content":"..."} -> {"ok":true,"result":{...}}
//   {"op":"flush"} | {"op":"status"} | {"op":"recall","query":"...","limit":5?}
//   {"op":"snapshot"} | {"op":"rebuildLocal","cid":"..."} | {"op":"rebuild"} | {"op":"forget","id":"..."}
//   {"op":"get","id":"..."} | {"op":"list","limit":N}
// Usage: node bridge.mjs <dataDir> <namespace> [storageDir]
//   dataDir = this "machine's" local index; storageDir (default dataDir/blobs) = stands in for the network.
import '@lighthouse-ai/store-local-fs'
import '@lighthouse-ai/embed-local'
import readline from 'node:readline'
import { createStorage, createEmbedder } from '@lighthouse-ai/core'
import { BatchedEngine } from '@lighthouse-ai/engine-batched'

const [dir, namespace, storageDir] = process.argv.slice(2)
const storage = await createStorage('local-fs', { dir: storageDir || dir + '/blobs' })
const embedder = await createEmbedder('local')
const memory = new BatchedEngine(storage, { namespace, embedder, dataDir: dir })
const out = (o) => process.stdout.write(JSON.stringify(o) + '\n')
out({ ok: true, ready: true })

for await (const line of readline.createInterface({ input: process.stdin })) {
  if (!line.trim()) continue
  try {
    const cmd = JSON.parse(line)
    let result
    if (cmd.op === 'remember') result = await memory.remember(cmd.content)
    else if (cmd.op === 'flush') result = await memory.flush()
    else if (cmd.op === 'status') result = await memory.status()
    else if (cmd.op === 'recall') result = await memory.recall(cmd.query, cmd.limit ? { limit: cmd.limit } : undefined)
    else if (cmd.op === 'snapshot') result = await memory.snapshotIndex()
    else if (cmd.op === 'rebuildLocal') result = await memory.rebuildLocal(cmd.cid)
    else if (cmd.op === 'rebuild') result = await memory.rebuild()
    else if (cmd.op === 'forget') result = await memory.forget(cmd.id)
    else if (cmd.op === 'get') result = await memory.get(cmd.id)
    else if (cmd.op === 'list') result = await memory.list({ limit: cmd.limit || 20 })
    else throw new Error('unknown op ' + cmd.op)
    out({ ok: true, result })
  } catch (e) {
    out({ ok: false, error: String(e?.stack || e) })
  }
}
