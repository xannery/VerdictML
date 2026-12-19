#!/bin/zsh
cd "${0:A:h}" || exit 1
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
fail(){ echo "$1"; read -r "?Нажми Enter для выхода."; exit 1; }
export OLLAMA_URL=http://127.0.0.1:11434
tags(){ curl -fs --max-time 2 "$OLLAMA_URL/api/tags"; }
if ! tags >/dev/null; then
  open -a Ollama || fail "Открой Ollama и повтори запуск."
  for n in {1..25}; do tags >/dev/null && break; sleep 1; done
fi
data=$(tags) || fail "Ollama не отвечает на порту 11434."
py=/opt/anaconda3/bin/python
[[ -x $py ]] || py=$(command -v python3)
models=("${(@f)$(echo "$data" | "$py" -c 'import json,sys; print("\n".join(m["name"] for m in json.load(sys.stdin)["models"] if "embed" not in m["name"] and "cloud" not in m["name"]))')}")
[[ -n "$models[1]" ]] || fail "Нет локальной чат-модели. В Терминале выполни ollama pull qwen2.5:3b и повтори запуск."
if (( ${models[(Ie)qwen2.5:3b]} )); then
  export OLLAMA_MODEL=qwen2.5:3b
elif (( ${#models} == 1 )); then
  export OLLAMA_MODEL="$models[1]"
else
  select choice in "${models[@]}"; do [[ -n "$choice" ]] && break; done
  export OLLAMA_MODEL="$choice"
fi
echo "Модель: $OLLAMA_MODEL"
"$py" -m uvicorn server:app --host 127.0.0.1 --port 8000 &
pid=$!
trap 'kill "$pid" 2>/dev/null' EXIT
for n in {1..25}; do
  sleep 1
  kill -0 "$pid" 2>/dev/null || fail "Сервер не запустился. Проверь сообщения выше."
  if curl -fs http://127.0.0.1:8000/openapi.json >/dev/null; then
    open http://127.0.0.1:8000
    echo "Проверяю ответ наставника. Остановка сервера — Ctrl+C."
    curl -fsS --max-time 70 -H 'Content-Type: application/json' -d '{"context":"Продажи выросли с 200 до 250 билетов.","question":"Как рассчитать прирост в процентах?"}' http://127.0.0.1:8000/mentor || echo "Не получил ответ. Проверь выбранную модель в Ollama."
    echo
    wait "$pid"
    exit
  fi
done
fail "Сервер не успел запуститься."
