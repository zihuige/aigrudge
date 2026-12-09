#!/bin/sh
# Download GSM8K (MIT licence) from OpenAI's grade-school-math repo.
mkdir -p data
B=https://raw.githubusercontent.com/openai/grade-school-math/master/grade_school_math/data
curl -sL $B/train.jsonl -o data/gsm8k_train.jsonl
curl -sL $B/test.jsonl  -o data/gsm8k_test.jsonl
