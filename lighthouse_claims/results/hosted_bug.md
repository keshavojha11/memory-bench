# Hosted Lighthouse Memory: upload bug (2026-12-10)

Error, returned by memory_flush (MCP) and by "Flush to Lighthouse" in the Memory dashboard:

    Upload to ipfs-filecoin failed: HTTP 403 {"success":false,"error":"Trial expired","details":"Your trial period has expired. Please upgrade to a paid plan"}

Seen 4 times: first benchmark ingest (at the 10th memory, auto-flush), a 1-memory test via MCP, and twice from
the dashboard. The last attempt came after the connected Storage account (0x77…222F) showed
"You have 14 days left in your 14-day free trial!" (0.02 KB of 5.00 GB used, after one web upload).
Evidence: the user's dashboard screenshots. All test memories were forgotten afterwards.
