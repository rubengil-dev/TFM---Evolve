"""Web server of the app: receives the requests and hands them to the code that does the work.

Endpoints:
- POST /api/read?mode=quick|full: PDF → Reading
- POST /api/correct: list of OddValue → Correction
- POST /api/calculate: Person → Result
- GET /api/health: the server is running
- Everything else: the web interface built by npm, if it is built

Errors:
- AppError: Give its code.
- DataError: Give the field that doesn't match the schema.

Logs: one line of JSON per request, with nothing of the user (see logs.py).

NOTE: Nothing is stored; between requests, the browser keeps the values.
"""

# Imports
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from os import stat_result
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.types import Scope

from bioage.app.calculate import calculate, choose_level
from bioage.app.correct import correct_values
from bioage.app.logs import crash_place, note, setup_logs, write_line
from bioage.app.pdf_reader.read_pdf import read_pdf
from bioage.app.predict import load_bundle
from bioage.app.schemas import AppError, Correction, Mode, OddValue, Person, Reading, Result
from bioage.app.utils import extras_known, max_missing, routine_missing
from bioage.config.model_levels import LEVEL_COLUMNS
from bioage.config.paths import FRONTEND_BUILD
from bioage.config.pdf_settings import MAX_PDF_MB


@asynccontextmanager
async def load_models(app: FastAPI) -> AsyncIterator[None]:
    """Load the models and set the logs once, when the server starts.

    Args:
        app: The web server.

    Yields:
        Nothing: the server runs meanwhile.
    """
    setup_logs()
    app.state.bundles = {level: load_bundle(level) for level in LEVEL_COLUMNS}
    yield


app = FastAPI(title="BioAge", lifespan=load_models)


@app.middleware("http")
async def log_requests(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    """Write one line per request of the API, also when the code fails; the health check is left out.

    Args:
        request: The request.
        call_next: What answers it.

    Returns:
        The answer.
    """
    if not request.url.path.startswith("/api/") or request.url.path == "/api/health":
        return await call_next(request)
    if request.url.path not in {route.path for route in app.routes}:
        note(request, endpoint="unknown")  # the path is written by whoever calls
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as error:
        note(request, error="crash", where=crash_place(error))
        write_line(request, 500, started)
        raise
    write_line(request, response.status_code, started)
    return response


@app.post("/api/read")
async def post_read(request: Request, mode: Mode) -> Reading:
    """PDF (raw body) → what was read from it.

    Args:
        request: Request with the PDF as its body.
        mode: Mode the user chose.

    Returns:
        What was read.
    """
    note(request, mode=mode)
    most = max_missing(request.app.state.bundles, mode)
    reading = await run_in_threadpool(read_pdf, await body_in_memory(request), most)
    known = set(reading.lab_values) | {odd.variable for odd in reading.odd}
    note(request, missing=routine_missing(known), extras=extras_known(known))
    return reading


async def body_in_memory(request: Request) -> bytes:
    """Body of a request, kept in memory (a file form is written to disk above 1 MB).

    Args:
        request: The request.

    Returns:
        Its body.

    Raises:
        AppError: If it is larger than the largest PDF accepted.
    """
    body = bytearray()
    async for chunk in request.stream():
        body += chunk
        if len(body) > MAX_PDF_MB * 1024**2:
            raise AppError("unreadable")
    return bytes(body)


@app.post("/api/correct")
def post_correct(odd: list[OddValue]) -> Correction:
    """Values corrected by the user → in model units, or odd again if still impossible.

    Args:
        odd: Odd values, with the text the user wrote.

    Returns:
        What was corrected and what is still odd.
    """
    return correct_values(odd)


@app.post("/api/calculate")
def post_calculate(person: Person, request: Request) -> Result:
    """Data of a person → result.

    Args:
        person: Data of the person.
        request: The request, to reach the models.

    Returns:
        Result to show.
    """
    known = set(person.lab_values)
    level = choose_level(person, request.app.state.bundles)
    model = request.app.state.bundles[level]["trained_on"]["code"]
    note(request, mode=person.mode, level=level, model=model)
    note(request, missing=routine_missing(known), extras=extras_known(known))
    return calculate(person, request.app.state.bundles)


@app.get("/api/health")
def get_health() -> dict[str, str]:
    """Tell that the server is running.

    Returns:
        Its status.
    """
    return {"status": "ok"}


@app.exception_handler(AppError)
def tell_error(request: Request, error: AppError) -> JSONResponse:
    """Error of the app → its code, for the front.

    Args:
        request: The request that failed.
        error: The error.

    Returns:
        Answer with the code.
    """
    note(request, error=error.code)
    return JSONResponse({"error": error.code}, status_code=422)


@app.exception_handler(RequestValidationError)
def tell_invalid_fields(request: Request, error: RequestValidationError) -> JSONResponse:
    """Data that does not match the schema → the fields at fault, without repeating their values.

    Args:
        request: The request that failed.
        error: The error.

    Returns:
        Answer with the fields.
    """
    note(request, error="invalid")
    fields = [{"field": list(detail["loc"]), "message": detail["msg"]} for detail in error.errors()]
    return JSONResponse({"invalid": fields}, status_code=422)


class FrontFiles(StaticFiles):
    """Files of the web interface, which the browser checks again on every visit."""

    def file_response(self, full_path: str, stat: stat_result, scope: Scope, status_code: int = 200) -> Response:
        """Answer with a file, asking the browser not to use it before checking it is still the same.

        Args:
            full_path: Where the file is.
            stat: Its size and dates.
            scope: The request.
            status_code: Code of the answer.

        Returns:
            The file.
        """
        response = super().file_response(full_path, stat, scope, status_code)
        response.headers["Cache-Control"] = "no-cache"  # after a deploy, an old page would ask for files gone
        return response


def serve_front(server: FastAPI, build: Path) -> None:
    """Serve the web interface at the root, after the API, so that the API answers first.

    Args:
        server: The web server.
        build: Folder with the built interface; if it does not exist (tests, development with Vite), nothing.
    """
    if build.is_dir():
        server.mount("/", FrontFiles(directory=build, html=True), name="front")


serve_front(app, FRONTEND_BUILD)
