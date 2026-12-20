#!/bin/bash
set -e
HF=~/llm-venv/bin/hf
$HF download unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF Qwen3-30B-A3B-Instruct-2507-UD-Q4_K_XL.gguf --local-dir ~/models/Qwen3-30B-A3B-Instruct-2507-GGUF
$HF download unsloth/Qwen3-30B-A3B-Thinking-2507-GGUF Qwen3-30B-A3B-Thinking-2507-UD-Q4_K_XL.gguf --local-dir ~/models/Qwen3-30B-A3B-Thinking-2507-GGUF
$HF download unsloth/Qwen4-35B-A3B-GGUF --include "UD-Q4_K_XL/*" --local-dir ~/models/Qwen4-35B-A3B-GGUF
echo DOWNLOAD_DONE
