#!/usr/bin/env bash
set -euo pipefail

HERMES_REF=d923a5eb487a17c0a68801bba9ef0f56c81040a8
OLLAMA_VERSION=0.40.11
MODEL=qwen3.8:27b-mtp-q4_K_M
MODEL_LAYER=sha256:f5f1dd8920d417aac2718b0bda3403da274301efdd6760b4f0f4b864ff2ad57d
UV_VERSION=0.11.21
ROOT=/opt/fmw
mkdir -p "$ROOT" /runs

apt-get update -qq && apt-get install -y -qq git ripgrep python3-venv zstd >/dev/null

if [ ! -x "$ROOT/venv/bin/python" ]; then
  mkdir -p "$ROOT/source"
  git -C "$ROOT/source" init -q
  git -C "$ROOT/source" remote add origin https://github.com/NousResearch/hermes-agent.git
  git -C "$ROOT/source" fetch -q --depth 1 origin "$HERMES_REF"
  git -C "$ROOT/source" checkout -q --detach FETCH_HEAD
  test "$(git -C "$ROOT/source" rev-parse HEAD)" = "$HERMES_REF"
  python3 -m venv "$ROOT/bootstrap"
  "$ROOT/bootstrap/bin/pip" install -q --disable-pip-version-check "uv==$UV_VERSION"
  UV_PYTHON_INSTALL_DIR="$ROOT/python" "$ROOT/bootstrap/bin/uv" venv -q --python 3.14 --python-preference only-managed "$ROOT/venv"
  "$ROOT/bootstrap/bin/uv" pip install -q --python "$ROOT/venv/bin/python" -e "$ROOT/source[anthropic]"
fi
"$ROOT/bootstrap/bin/uv" pip freeze --python "$ROOT/venv/bin/python" > /runs/uv-freeze.txt

if ! command -v ollama >/dev/null || ! ollama --version 2>/dev/null | grep -q "$OLLAMA_VERSION"; then
  curl -fsSL https://ollama.com/install.sh -o "$ROOT/ollama-install.sh"
  OLLAMA_VERSION="$OLLAMA_VERSION" sh "$ROOT/ollama-install.sh" >/runs/ollama-install.log 2>&1
fi
ollama --version

if ! curl -sf http://127.0.0.1:11434/api/version >/dev/null; then
  OLLAMA_CONTEXT_LENGTH=262144 OLLAMA_KEEP_ALIVE=30m OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_NUM_PARALLEL=1 \
    OLLAMA_HOST=127.0.0.1:11434 nohup ollama serve >>/runs/ollama-server.log 2>&1 &
  for _ in $(seq 60); do curl -sf http://127.0.0.1:11434/api/version >/dev/null && break; sleep 2; done
fi
ollama pull "$MODEL" >/runs/ollama-pull.log 2>&1
MANIFEST=$(ls /usr/share/ollama/.ollama/models/manifests/registry.ollama.ai/library/qwen3.8/27b-mtp-q4_K_M 2>/dev/null || ls ~/.ollama/models/manifests/registry.ollama.ai/library/qwen3.8/27b-mtp-q4_K_M)
grep -q "$MODEL_LAYER" "$MANIFEST" && echo "MODEL_LAYER_MATCH $MODEL_LAYER" || { echo "MODEL LAYER MISMATCH"; exit 3; }
sha256sum "$MANIFEST" | tee /runs/model-manifest.sha256

if [ ! -d /evidence/inputs ]; then
  mkdir -p /evidence
  tar -xzf /content/corpus-v1.1.tgz -C /evidence
  (cd /evidence && sha256sum -c --quiet SHA256SUMS) && echo CORPUS_OK
  chmod -R a-w /evidence
fi
id fmw >/dev/null 2>&1 || useradd -m -s /bin/bash fmw
chmod 700 /runs /content
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader | tee /runs/gpu.txt
echo SETUP_DONE
