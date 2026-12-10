# Lighthouse SDK bridge

`bridge.mjs` is a small Node process that wraps Lighthouse's memory SDK (`@lighthouse-ai/core`, `engine-batched`,
`embed-local`, `store-local-fs`). Python (`../lighthouse_system.py`, `../lighthouse_claims/lh.py`) talks to it over
stdin/stdout, one JSON line per call. Install once with `npm install`.
