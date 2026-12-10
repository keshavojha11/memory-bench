# HOW THIS WORKS
# 1. One list of every system in the experiment, by name.
# 2. Every system has the same two methods: ingest(chat) and retrieve(question) -> list of text.
# 3. dry_run.py and run.py look systems up here, so adding a system means adding one line.
from baseline_a import BaselineA
from baseline_b import BaselineB
from mem0_system import Mem0System
from supermemory_system import SupermemorySystem
from obsidian_wiki_system import ObsidianWikiSystem, ObsidianWikiMsgSystem
from lighthouse_system import LighthouseSystem, LighthouseK10System

SYSTEMS = {
    "baseline_a": BaselineA,
    "baseline_b": BaselineB,
    "mem0": Mem0System,
    "supermemory": SupermemorySystem,
    "obsidian_wiki": ObsidianWikiSystem,
    "obsidian_wiki_msg": ObsidianWikiMsgSystem,
    "lighthouse": LighthouseSystem,
    "lighthouse_k10": LighthouseK10System,
}
