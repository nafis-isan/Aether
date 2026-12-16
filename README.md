<div align="center">
  <img src="./frontend/public/aether-wordmark.png" alt="Aether" width="720" />
</div>

Aether is a personal AI assistant built in phases according to `AETHER_MASTER_BLUEPRINT.md`.

## Foundation and implemented phases

This repository contains:

- Nuxt 4 frontend at `frontend/`
- FastAPI backend at `backend/`
- Local MySQL development using Laragon on `localhost:3306`
- Account registration/login, owner-scoped conversations, and MySQL migrations
- OpenRouter chat with selectable general, coding, reasoning, and vision/audio-capable model options; provider streaming is displayed live, while chat input currently remains text-only
- Conversation editing, feedback, rename/delete, share/revoke, Markdown rendering, code highlighting, LaTeX, and export controls
- Goal-oriented LangGraph workflow with explicit orchestrator, memory, planning, tool, coding, research, and general-worker nodes; ordered plans, event progress, and MySQL recovery checkpoints. Plan steps execute sequentially.
- Bounded model/tool execution with provider-reported cost checks and a cooperative run-stop endpoint
- User-approved task creation, task APIs, and user-controlled memory
- Authenticated WebSocket activity replay and reconnect

## Quick start

### MySQL (Laragon)

- Start MySQL in Laragon.
- Ensure MySQL is running on `localhost:3306` and the `aether_db` database exists.
- If Laragon credentials differ from `root` with an empty password, change `DATABASE_URL` in `backend/.env`.

### Backend

```bash
cd backend
Copy-Item .env.example .env
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Before starting the backend, set a unique `JWT_SECRET` and your OpenRouter key in `backend/.env`.
`LOCAL_AUTH_MODE=true` is the default for this local Laragon setup: Aether opens directly into a single local profile and binds to `127.0.0.1`. Local mode rejects requests from non-loopback clients and untrusted browser origins; do not expose or reverse-proxy the backend. It is intended for one trusted Windows account and does not protect data from other people or processes using the same account. Existing registered accounts and their data are left unchanged and are not merged into the local profile.
To restore account registration and login, set `LOCAL_AUTH_MODE=false`; authentication is then required for protected API routes.
The interactive API is available at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Environment files

- Frontend: `frontend/.env.example`
- Backend: `backend/.env.example`

## Awwwards MCP in VS Code

The workspace MCP server is configured in `.vscode/mcp.json`. It runs the pinned
`awwwards-mcp@1.16.1` package through `npx`; you do not need to add it to the
frontend dependencies or run `npm install` for it. Node.js 22.13 or newer is
required.

To use it:

1. Open this repository as a folder in VS Code.
2. Open `.vscode/mcp.json` and choose **Start** for the `awwwards` server when
   VS Code prompts, or start it from the MCP server controls in the Chat view.
3. In Copilot Chat, select **Agent** mode and ask for design research, for
   example: “Use Awwwards MCP to find references for a minimal dark AI
   workspace, then summarize the visual patterns.”
4. Approve the server the first time if VS Code asks. Restart the server after
   changing its configuration.

The standard `npx` setup provides the core MCP tools. Browser capture and
screenshot-analysis tools require the optional Playwright/Chromium setup
described by the `awwwards-mcp` package documentation. No API key is required.

## Notes

- Real secrets must never be committed.
- Replace `JWT_SECRET` in `backend/.env` with a unique random value of at least 32 characters before starting the backend. A value can be generated with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- `OPENROUTER_API_KEY` is only read by the backend and must never be added to frontend runtime configuration.

## Authentication and AI chat

- `GET /api/v1/auth/mode` reports whether local authentication bypass is active.
- With the default local mode, Aether automatically creates/reuses one internal local profile; the UI skips login and API requests do not need a bearer token. Registration/login endpoints are disabled in this mode.
- Set `LOCAL_AUTH_MODE=false` to use `POST /api/v1/auth/register` with `email`, `password` (at least 12 characters), and `name`, then log in at `POST /api/v1/auth/login`; send the returned `access_token` as `Authorization: Bearer <token>`.
- Use `GET /api/v1/auth/me` to verify the current account/profile.
- Send a message using `POST /api/v1/chat` with `{"message":"Hello","model_role":"general"}`. Omit `conversation_id` to start a conversation or pass the returned ID to continue it. The response is streamed to the chat over the authenticated WebSocket event history.
- Available `model_role` values:

  | Role | Default OpenRouter model | Intended use |
  | --- | --- | --- |
  | `general` | `nvidia/nemotron-3-ultra-550b-a55b:free` | General chat; larger model |
  | `coding` | `cohere/north-mini-code:free` | Coding |
  | `glm` | `z-ai/glm-5.3:free` | General chat, coding, and reasoning |
  | `fast` | `nvidia/nemotron-3.5-lightning:free` | Fast general chat |
  | `vision` | `nvidia/nemotron-3.5-super-vl:free` | Model designed for images and video |
  | `gemma` | `google/gemma-4-31b-it:free` | Model designed for images and video |
  | `omni` | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | Model designed for images, audio, and video |

  These model IDs can be overridden with `PRIMARY_MODEL`, `CODING_MODEL`, `GLM_MODEL`, `FAST_MODEL`, `VISION_MODEL`, `GEMMA_MODEL`, and `OMNI_MODEL` in `backend/.env`. Model availability and free-tier limits are controlled by OpenRouter.
- **Multimodal limitation:** the current Aether chat sends text only. Selecting `vision`, `gemma`, or `omni` does not enable image, video, or audio upload; those models currently receive text prompts only. Microphone and spoken replies are not enabled.
- List owned conversations at `GET /api/v1/conversations` and messages at `GET /api/v1/conversations/{conversation_id}/messages`.
- Rename or delete a conversation with `PATCH` or `DELETE /api/v1/conversations/{conversation_id}`. Edit a user message or save feedback with `PATCH /api/v1/conversations/{conversation_id}/messages/{message_id}`.
- Create a read-only share link with `POST /api/v1/conversations/{conversation_id}/share`, read it at `GET /api/v1/shared/{share_token}`, and revoke it with `DELETE /api/v1/conversations/{conversation_id}/share`. The `20261216_0007` migration adds the required sharing fields; run `python -m alembic upgrade head` after updating an existing database.
- The response includes `run_id`, `selected_agent`, and `pending_approval_id` when an agent action needs a decision.
- Review pending actions at `GET /api/v1/approvals`, then approve/reject with `POST /api/v1/approvals/{approval_id}/decision` and `{"approve":true}` or `{"approve":false}`. A task is not created until it is approved.
- Manage owned tasks at `/api/v1/tasks`. Manage explicit, user-approved memories at `/api/v1/memory`; memories are not captured automatically, and credential-like values are rejected.
- Connect to `/ws/chat/{conversation_id}` using the `aether` and `aether.bearer.<access_token>` WebSocket subprotocols. The optional `after` query parameter is a JSON object mapping run IDs to their last received sequence, e.g. `{"run-id":12}`. Events are replayed from MySQL and new events are polled from the database, so reconnect does not depend on in-memory server state.
- Resume failed workflows with `POST /api/v1/agents/runs/{run_id}/resume`; inspect persisted activity at `GET /api/v1/agents/runs/{run_id}/events`.
- Stop an active run with `POST /api/v1/agents/runs/{run_id}/stop`. Multi-action requests show their plan and step progress in the workspace.
- Pause a run at its next safe checkpoint with `POST /api/v1/agents/runs/{run_id}/pause`, then continue it with the resume endpoint. Redirecting starts a new run and carries forward completed step results.
- Live chat streams text through the authenticated WebSocket event history. The Execution panel shows provider-reported token/cost totals and bounded tool input/output details; cost is marked unavailable when the provider omits it.
- Configure plan, model-call, tool-call, context, completion-token, time, and reported-cost limits with the `AGENT_MAX_*` settings in `backend/.env.example`. The cost setting depends on provider usage reporting; hard call/token/time limits also apply.
- Web search is disabled by default; set `WEB_SEARCH_ENABLED=true` in `backend/.env` to request OpenRouter's web plugin. Chat moderation currently uses a small set of basic blocked phrases and is not a comprehensive moderation service.
- Browser automation remains opt-in. It can open allowlisted pages and, with explicit model-sharing consent, read or search visible page text; it cannot click or submit. See [Agent execution](./docs/AGENT_EXECUTION.md) and [Local browser automation](./docs/LOCAL_BROWSER_AUTOMATION.md).
- Passwords use Argon2id hashing; chat messages and conversations are scoped to their owner in MySQL.
- OpenRouter reasoning details are preserved server-side for model continuation and are not included in chat API responses.
- The Nuxt homepage provides local single-user startup by default, plus account registration/login when local mode is disabled; it also includes conversation history, model selection, live agent activity, approval actions, and memory controls. Chat controls include new conversation, stop, regenerate, edit prompt, thumbs feedback, persona selection, temperature adjustment, dark mode, conversation sharing, and an estimated context indicator.
- Markdown responses can render code blocks with syntax highlighting and mathematical notation with LaTeX. The app is text-only: file, image, video, and audio inputs are not currently sent to the model.
- The chat workspace displays the selected run's agent architecture and activity, and supports keyboard shortcuts:
  - `Enter` sends a message; `Shift+Enter` inserts a new line.
  - `Ctrl/Cmd+K` searches conversations.
  - `Ctrl/Cmd+Alt+N` starts a new conversation.
  - `Ctrl/Cmd+Alt+P` opens Memory.
  - `Ctrl/Cmd+L` focuses the message input.
  - `Ctrl/Cmd+/` opens the shortcut list; `Esc` closes the active dialog.
- Copy an assistant response to the clipboard using the **Salin** button on that response.
- Regenerate the latest assistant response with **Coba lagi**; the same user prompt is reused and the existing answer is replaced.
- Export a conversation from its chat controls; export saved task artifacts as PDF or Word (`.docx`) from the artifact preview.

## Verification

Run backend tests and apply/check migrations from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
```

Build the frontend from `frontend/` with `npm run build`.
