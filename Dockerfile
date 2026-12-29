# Web client
FROM node:22-slim AS web
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
# Empty API base: the client talks to the origin that served it.
RUN VITE_API_BASE= npm run build

# Python dependencies, installed from uv.lock
FROM python:3.13-slim AS deps
WORKDIR /app
RUN pip install --no-cache-dir uv==0.14.0
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.13-slim
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN useradd --system --uid 10001 app
COPY --from=deps /app/.venv ./.venv
COPY server/ ./server/
COPY --from=web /web/dist ./web/dist
# The leaderboard file is the only thing the app writes.
RUN mkdir data && chown app data
USER app
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn server.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
