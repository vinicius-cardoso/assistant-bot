import os
import json
import time
import shlex
import subprocess
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNTIME_DIR = os.path.join(BASE_DIR, "runtime")
STATE_FILE = os.path.join(RUNTIME_DIR, "state.json")

CODEX_CLI = os.getenv("CODEX_CLI", "codex")
CODEX_CLI_ARGS = os.getenv(
    "CODEX_CLI_ARGS",
    "exec --skip-git-repo-check --color never",
)
CODEX_TIMEOUT = int(os.getenv("CODEX_TIMEOUT", "120"))

def set_state(state: str) -> None:
    os.makedirs(RUNTIME_DIR, exist_ok=True)
    data = {"state": state, "ts": time.time()}
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, STATE_FILE)

def _extract_codex_message(raw_output: str) -> str:
    lines = [line.rstrip() for line in raw_output.splitlines()]
    blocks = []
    i = 0
    while i < len(lines):
        if lines[i].strip() == "codex":
            i += 1
            block = []
            while i < len(lines):
                line = lines[i]
                stripped = line.strip().lower()
                if stripped in {"tokens used", "tool results", "tool result"}:
                    break
                block.append(line)
                i += 1
            text = "\n".join(block).strip()
            if text:
                blocks.append(text)
        else:
            i += 1

    if blocks:
        return blocks[-1]

    lines = [line.strip() for line in raw_output.splitlines() if line.strip()]
    return lines[-1] if lines else ""

def ask_codex(prompt: str) -> str:
    cmd = [CODEX_CLI] + (shlex.split(CODEX_CLI_ARGS) if CODEX_CLI_ARGS else [])
    try:
        proc = subprocess.run(
            cmd,
            input=prompt,
            text=True,
            capture_output=True,
            timeout=CODEX_TIMEOUT,
            check=True,
        )
    except FileNotFoundError as e:
        raise RuntimeError(
            f"Codex CLI não encontrado: {CODEX_CLI}. Ajuste CODEX_CLI."
        ) from e
    except subprocess.CalledProcessError as e:
        stderr = (e.stderr or "").strip()
        msg = f"Codex CLI falhou com código {e.returncode}."
        if stderr:
            msg += f" Detalhes: {stderr}"
        raise RuntimeError(msg) from e
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(f"Codex CLI excedeu timeout de {CODEX_TIMEOUT}s.") from e

    raw_output = (proc.stdout or "").strip()
    if not raw_output:
        return ""

    return _extract_codex_message(raw_output)

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    user_text = update.message.text.strip()

    try:
        set_state("listening")
        # dica: você pode responder "recebi" aqui se quiser
        set_state("thinking")

        prompt = (
            "Você é um assistente pessoal rodando localmente. "
            "Responda em português, curto e útil.\n\n"
            f"Mensagem do usuário: {user_text}\n\n"
            "Resposta:"
        )

        answer = ask_codex(prompt)

        set_state("speaking")
        await update.message.reply_text(answer if answer else "Não consegui gerar resposta.")
        set_state("idle")

    except Exception as e:
        set_state("error")
        await update.message.reply_text(f"Erro: {e}")

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Defina TELEGRAM_BOT_TOKEN no ambiente.")

    set_state("idle")
    app = Application.builder().token(token).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.run_polling(close_loop=False)

if __name__ == "__main__":
    main()
