#!/usr/bin/env bash
# Starts a local LiteLLM proxy that turns Claude Code's Anthropic Messages requests into
# NVIDIA NIM (OpenAI-format) calls, so an agent can run on a NIM-hosted model.
# Env: NIM_MODEL (model id on build.nvidia.com, like org/model-name), NVIDIA_NIM_API_KEY.
#      NIM_PRINT_CONFIG=1 prints the proxy config and stops (used by the tests).
# The proxy listens on 127.0.0.1:4000 only; the workflow then points llm_base_url at it.
set -euo pipefail
: "${NIM_MODEL:?NIM_MODEL is required}"
PORT=${NIM_PORT:-4000}
# The id goes into a YAML file and a command line: refuse anything that is not a model id.
case "$NIM_MODEL" in *[!A-Za-z0-9._/:-]*|"") echo "::error::the model input is not a valid model id" >&2; exit 1 ;; esac
CONFIG=${NIM_CONFIG:-nim-proxy.yaml}
# drop_params: Claude Code sends fields (thinking, cache_control...) a NIM model does not know
cat > "$CONFIG" <<YAML
model_list:
  - model_name: "$NIM_MODEL"
    litellm_params:
      model: "nvidia_nim/$NIM_MODEL"
      api_key: "os.environ/NVIDIA_NIM_API_KEY"
litellm_settings:
  drop_params: true
general_settings:
  master_key: "sk-nim-local"
YAML
[ "${NIM_PRINT_CONFIG:-}" = 1 ] && { cat "$CONFIG"; exit 0; }
[ -n "${NVIDIA_NIM_API_KEY:-}" ] || { echo "::error::llm_base_url=nim but the NVIDIA_NIM_API_KEY secret is empty" >&2; exit 1; }
python3 -m pip install -q "litellm[proxy]==1.113.0"
nohup litellm --config "$CONFIG" --host 127.0.0.1 --port "$PORT" > nim-proxy.log 2>&1 &
for _ in $(seq 1 60); do
  curl -fs "http://127.0.0.1:$PORT/health/liveliness" >/dev/null 2>&1 && { echo "NIM proxy up for $NIM_MODEL"; exit 0; }
  sleep 2
done
echo "::error::the NIM proxy did not start (log kept in the runner, not printed: it may echo requests)" >&2
exit 1
