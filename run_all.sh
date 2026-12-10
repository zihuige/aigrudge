#!/bin/sh
# Full pipeline. Resumable: re-running skips finished (question, condition) pairs.
# Usage: ./run_all.sh nothink|think [N_QUESTIONS]
set -e
MODE=${1:-nothink}; N=${2:-200}
[ -f data/gsm8k_test.jsonl ] || ./fetch_data.sh
ollama pull qwen3:4b-instruct; ollama pull qwen3:4b
pgrep -f "ollama serve" >/dev/null || (OLLAMA_FLASH_ATTENTION=1 OLLAMA_KV_CACHE_TYPE=q8_0 nohup ollama serve >/dev/null 2>&1 &) && sleep 4
[ -f results/warmup_$MODE.jsonl ] || python3 warmup.py $MODE
python3 run_test.py $MODE $N results/test_$MODE.jsonl
python3 analyze.py results/test_$MODE.jsonl | tee results/summary_$MODE.txt
# Replication (new questions + shifted feedback pairing):
#   python3 run_test.py nothink 200 results/test_nothink_rep.jsonl 5 rep
