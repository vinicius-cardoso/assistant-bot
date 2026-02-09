# Repository Guidelines

## Project Structure & Module Organization
- `bot/bot.py` contains the Telegram bot that calls a local Ollama endpoint and writes UI state to `runtime/state.json`.
- `ui/display.py` is a fullscreen Pygame UI that reads `runtime/state.json` and renders faces from `assets/faces/`.
- `assets/faces/` holds the PNG sprites for each bot state (`idle.png`, `thinking.png`, `speaking.png`, etc.).
- `runtime/` stores generated state; treat it as ephemeral output.
- `venv/` is a local Python virtual environment; keep it out of commits.
- `ollama-linux-arm64.tar.zst` is a bundled Ollama artifact used outside the Python code.

## Build, Test, and Development Commands
- Run the bot: `python bot/bot.py`
- Run the display UI: `python ui/display.py`
- Required environment variables: `TELEGRAM_BOT_TOKEN` (required), `OLLAMA_URL` (default `http://127.0.0.1:11434/api/generate`), `OLLAMA_MODEL` (default `llama3.1:8b`).
- No build system or task runner is configured in this repository.

## Coding Style & Naming Conventions
- Language: Python 3.
- Indentation: 4 spaces; avoid tabs.
- Naming: `snake_case` for functions/variables, `UPPER_SNAKE_CASE` for constants.
- Keep modules small and focused (bot logic in `bot/`, UI logic in `ui/`).
- No formatter or linter is configured; follow PEP 8 where practical.

## Testing Guidelines
- No test framework or test directory is currently present.
- If you add tests, place them under `tests/` and name files `test_*.py`.

## Commit & Pull Request Guidelines
- This workspace has no `.git` history available, so no existing commit convention can be inferred.
- Use clear, imperative commit messages (example: `Add idle state sprite`).
- Pull requests should include a short summary, how to run the change locally, and screenshots for UI changes.

## Configuration & Security Notes
- Do not commit secrets; `TELEGRAM_BOT_TOKEN` should be provided via environment variables.
- `runtime/state.json` is generated at runtime and should not be treated as a source file.
