# BioAge in a container (plan B to Vercel, e.g. Render): Node builds the front, then FastAPI serves it with the API on the port 7860

# Front: built here and thrown away, so that Node does not reach the final image
FROM node:24-slim AS front
WORKDIR /front
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# App: Python with the app dependencies and the web group, without the analysis libraries
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /bin/uv

# Not as root: the user 1000, the one most hosts expect
RUN useradd --create-home --uid 1000 user
USER user
WORKDIR /home/user/app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/home/user/app/.venv/bin:$PATH"

# Dependencies before the code: a change in the code does not install them again
COPY --chown=user pyproject.toml uv.lock README.md LICENSE ./
RUN uv sync --frozen --no-dev --group web --no-install-project

# The project, installed from this folder: paths.py finds models/ from where its file is
COPY --chown=user src/ src/
COPY --chown=user models/ models/
RUN uv sync --frozen --no-dev --group web
COPY --chown=user --from=front /front/dist frontend/dist

EXPOSE 7860

# Health: Docker asks /api/health every 30 s and marks the container unhealthy if it stops answering
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:7860/api/health', timeout=4)"]

CMD ["uvicorn", "bioage.app.api:app", "--host", "0.0.0.0", "--port", "7860"]
