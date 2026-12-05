"""Build the student app: a sign-in page and one Gradio app with tabs by role.

Signed-out visits go to ``/signin``; the app lives at ``/app/``. Gradio's
``auth_dependency`` re-checks the signed cookie on every request, and every
handler re-resolves the viewer. See the trust boundaries in
``docs/ARCHITECTURE.md``.
"""

from __future__ import annotations

import os
import threading
import time
from datetime import date, datetime
from pathlib import Path
from typing import Any

# Must be set before Gradio is imported: it also disables the version check.
os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"

import gradio as gr  # noqa: E402
from fastapi import FastAPI, Request  # noqa: E402
from fastapi.responses import FileResponse, PlainTextResponse, RedirectResponse  # noqa: E402

from lerni.student.ahead import AheadStore  # noqa: E402
from lerni.student.area_sorter import AreaSorter  # noqa: E402
from lerni.student.bank import BankStore  # noqa: E402
from lerni.student.concepts import ConceptStore  # noqa: E402
from lerni.student.conversation import ChatModel, Conversations  # noqa: E402
from lerni.student.educator_agent import EducatorChats
from lerni.student.feedback import FeedbackStore  # noqa: E402
from lerni.student.garage import Garage  # noqa: E402
from lerni.student.guidance import GuidanceStore  # noqa: E402
from lerni.student.interests import MapStore  # noqa: E402
from lerni.student.ledger import Ledger  # noqa: E402
from lerni.student.logs import ConversationLog  # noqa: E402
from lerni.student.meaning import Embedder  # noqa: E402
from lerni.student.money import COINS  # noqa: E402
from lerni.student.morning import SuggestionStore, run_morning  # noqa: E402
from lerni.student.pictures import PicturesDesk, PicturesStore  # noqa: E402
from lerni.student.points import PointsStore  # noqa: E402
from lerni.student.race import AHEAD_RACES, NIGHT_RACES, Quizzer, RaceDesk  # noqa: E402
from lerni.student.reading import FIRST_RACE, ReadingDesk, ReadingStore  # noqa: E402
from lerni.student.results import ResultsLog  # noqa: E402
from lerni.student.schedule import (  # noqa: E402
    NIGHT_TRIES,
    PURGE_HOUR,
    RETRY_SECONDS,
    WAIT_SECONDS,
    WRITE_HOUR,
    seconds_until,
)
from lerni.student.signin import SignIn, cookie_name, load_secret  # noqa: E402
from lerni.student.spelling import SpellingDesk, SpellingStore  # noqa: E402
from lerni.student.students import (  # noqa: E402
    AccountError,
    Kind,
    StudentStore,
    default_data_dir,
)
from lerni.student.tagging import MapKeeper, Tagger  # noqa: E402
from lerni.student.upload import Uploader  # noqa: E402
from lerni.student.usage import Usage  # noqa: E402
from lerni.student.voice import Speech  # noqa: E402
from lerni.student.web.games import SOUNDS  # noqa: E402
from lerni.student.web.main import build_main_view  # noqa: E402
from lerni.student.web.signin_page import APP_PATH, add_signin_routes, icon_head  # noqa: E402
from lerni.student.writing import WritingDesk, WritingStore  # noqa: E402

# Upload's 5 MB limit plus room for the form around the file.
MAX_UPLOAD_REQUEST = 5_000_000 + 64_000

# System fonts only, so the iPad never loads fonts from the internet.
_SYSTEM_FONTS = ("-apple-system", "system-ui", "Helvetica Neue", "Arial", "sans-serif")
_MONO_FONTS = ("ui-monospace", "Menlo", "monospace")

# The app's few style rules; everything else is Gradio's theme, all local.
_CSS = """
/* the chats' own trash icon is hidden: "New conversation" is the one way to start over */
#lerni-ask-chat button[aria-label="Clear"], #lerni-home-chat button[aria-label="Clear"] {
  display: none;
}
/* 16px text in fields, so iPhone Safari doesn't zoom in and shift the page on tap */
.gradio-container input, .gradio-container textarea { font-size: 16px !important; }
/* use the whole screen: thin margins, small gaps, a one-line header, bigger chat text */
.gradio-container { padding: 4px 8px !important; max-width: 100% !important;
  --layout-gap: 8px; }
.gradio-container .main { padding: 0 !important; }
.lerni-header { align-items: center !important; flex-wrap: nowrap !important; }
.lerni-header > * { flex: none !important; min-width: 0 !important; width: auto !important; }
.lerni-header > .lerni-title { flex: 1 !important; }
/* the menu replaces the tab bar: ☰ and the section's name, and a drawer from the left */
.tab-wrapper { display: none !important; }
.lerni-menu-btn { font-size: 26px; line-height: 1; padding: 4px 10px; background: none; }
.lerni-title p { font-size: 18px; margin: 0; }
.lerni-usage { background: #fef3c7; color: #78350f; border-radius: 8px; padding: .4rem .7rem; }
#lerni-drawer { position: fixed !important; top: 0; bottom: 0; left: 0; z-index: 1001;
  width: min(80vw, 320px); padding: 16px !important; overflow-y: auto;
  background: var(--background-fill-primary); box-shadow: 2px 0 12px rgba(0, 0, 0, .2);
  transform: translateX(-105%); transition: transform .2s ease; }
#lerni-drawer.lerni-open { transform: none; }
.lerni-backdrop { display: none; position: fixed; inset: 0; z-index: 1000;
  background: rgba(0, 0, 0, .35); }
.lerni-backdrop.lerni-open { display: block; }
.lerni-nav-item { justify-content: flex-start !important; font-size: 18px !important;
  padding: 12px !important; background: none !important; box-shadow: none !important; }
.lerni-nav-item.lerni-here { background: var(--color-accent-soft) !important;
  font-weight: 600; }
#lerni-ask-chat :is(p, li), #lerni-home-chat :is(p, li) { font-size: 19px !important;
  line-height: 1.45 !important; }
.lerni-type textarea { font-size: 18px !important; }
/* the chat fills the screen above the dock (talk.js sizes it exactly) */
#lerni-ask-chat, #lerni-home-chat { height: calc(100dvh - 330px) !important;
  min-height: 160px; }
/* goal progress this week, by area: a row per goal with a bar, then ⭐ and car chips */
.lerni-week h3 { margin: 4px 0 6px; }
.lerni-week-row { display: grid; grid-template-columns: minmax(0, 1fr) 72px 60px; gap: 8px;
  align-items: center; padding: 5px 0; border-bottom: 1px solid var(--border-color-primary); }
.lerni-week-row > span:first-child { overflow-wrap: anywhere; }
.lerni-week-bar { height: 8px; border-radius: 4px; background: var(--border-color-primary);
  overflow: hidden; }
.lerni-week-bar i { display: block; height: 8px; background: #1d9e75; }
.lerni-week-area { display: flex; justify-content: space-between; font-weight: 600;
  margin: 10px 0 2px; }
.lerni-area p { margin: 10px 0 0 !important; color: var(--body-text-color-subdued); }
.lerni-of { text-align: right; color: var(--body-text-color-subdued); font-size: 14px; }
.lerni-chip { display: inline-block; margin: 8px 6px 0 0; padding: 2px 10px; border-radius: 8px;
  background: var(--color-accent-soft); font-size: 14px; }
/* MentalMap list: full-width rows with the 🗑 at the right; fields at 16px for iPhone */
.lerni-item { flex-wrap: nowrap !important; gap: 6px !important; align-items: center; }
.lerni-item button:first-child { justify-content: flex-start; text-align: left; }
.lerni-add input, .lerni-add textarea, .lerni-detail textarea { font-size: 16px !important; }
.lerni-detail { padding-left: 12px; border-left: 3px solid #93c5fd; }
/* Games: a coming-soon placeholder, centered */
.lerni-soon { text-align: center; padding: 15vh 1rem; }
/* typed questions in races (v4.11): a missed word's letters marked, and the blocks */
.lerni-spell-word { font-family: ui-monospace, monospace; font-size: 24px; font-weight: 600; }
.lerni-spell-word mark { background: #C0DD97; color: #173404; border-radius: 3px; }
.lerni-pic { display: grid; gap: 6px; justify-content: center; margin: 4px auto 8px; }
.lerni-pic span { width: 36px; height: 36px; font-size: 28px; line-height: 36px;
  text-align: center; }
.lerni-pic .lerni-sq { background: #7F77DD; border-radius: 6px; }
.lerni-pile { display: flex; flex-wrap: wrap; gap: 4px; justify-content: center; max-width: 320px; }
.lerni-row-empty { height: 40px; border: 2px dashed #888780; border-radius: 8px; margin: 6px 0; }
.lerni-pic-rows { max-width: 320px; margin: 0 auto; }
/* money (v4.11.1): bills, a price tag, and coins at their real sizes, side by side */
.lerni-money { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center;
  align-items: center; margin: 4px auto 8px; max-width: 340px; }
.lerni-coin { display: flex; flex-direction: column; align-items: center; font-size: 12px; }
.lerni-coin img { border-radius: 50%; }
.lerni-bill { width: 110px; height: 50px; border-radius: 6px; background: #C0DD97;
  border: 2px solid #3B6D11; color: #173404; font-size: 22px; font-weight: 600;
  display: flex; align-items: center; justify-content: center; }
.lerni-price { display: flex; flex-direction: column; align-items: center; font-size: 36px; }
.lerni-price small { font-size: 15px; border: 1px solid var(--border-color-primary);
  border-radius: 4px; padding: 0 6px; }
.lerni-ruler { display: block; width: 100%; max-width: 360px; margin: 4px auto 8px;
  color: var(--body-text-color-subdued); }
.lerni-credit { font-size: 11px; color: var(--body-text-color-subdued); text-align: center; }
/* reading races (v4.13): the passage above the track, folded by a tap, and order cards */
.lerni-passage { border: 1px solid var(--border-color-primary); border-radius: 12px;
  padding: 8px 12px; background: var(--block-background-fill); }
.lerni-passage summary { font-weight: 600; font-size: 17px; cursor: pointer; }
.lerni-passage-text { max-height: 40vh; overflow-y: auto; font-size: 18px; line-height: 1.6; }
.lerni-passage-text p { margin: 8px 0; }
.lerni-order { display: flex; flex-direction: column; gap: 8px; width: 100%; max-width: 480px;
  margin: 0 auto; }
.lerni-order-item { display: flex; gap: 10px; align-items: flex-start; text-align: left;
  padding: 10px; border-radius: 10px; border: 1px solid var(--border-color-primary);
  background: var(--block-background-fill); font-size: 17px; min-height: 44px; }
.lerni-order-item b { flex: 0 0 26px; height: 26px; border-radius: 13px; font-size: 15px;
  border: 1px solid var(--border-color-primary); display: flex; align-items: center;
  justify-content: center; }
.lerni-order-item.lerni-on b { background: var(--color-accent-soft); }
.lerni-order-hint { font-size: 14px; color: var(--body-text-color-subdued); margin: 0;
  text-align: center; }
#lerni-dock-typed:has(.lerni-order) #lerni-typed { display: none !important; }
/* writing races (v4.14): the checklist above the paragraph field */
.lerni-checklist { width: 100%; max-width: 480px; margin: 0 auto; font-size: 17px; }
.lerni-checklist ul { list-style: none; padding: 0; margin: 4px 0; }
.lerni-checklist li { margin: 4px 0; }
.lerni-checklist p { margin: 6px 0; }
#lerni-paragraph textarea { font-size: 16px !important; }
#lerni-dock-write .lerni-checklist, #lerni-dock-write #lerni-paragraph { width: 100%; }
#lerni-dock-write .gr-button { min-height: 44px; }
.lerni-soon div { font-size: 120px; line-height: 1; }
.lerni-soon p { font-size: 26px !important; font-weight: 700; margin-top: 1rem; }
.lerni-dock { align-items: center; gap: 8px !important; }
.lerni-dock .lerni-type { width: 100%; }
/* Talk or Type: the voice dock shows one of them, Talk until the student picks Type */
.lerni-voice:not([data-mode="type"]) .lerni-type { display: none !important; }
.lerni-voice[data-mode="type"] .lerni-talk,
.lerni-voice[data-mode="type"] [id^="lerni-preview-"] { display: none !important; }
.lerni-mode { display: flex; width: fit-content; margin: 0 auto; border-radius: 999px;
  border: 1px solid var(--border-color-primary); overflow: hidden; font-size: 16px; }
.lerni-mode button { padding: 6px 18px; background: none; }
.lerni-mode button[aria-pressed="true"] { background: var(--color-accent-soft);
  font-weight: 600; }
/* Hold to talk: a big round button for the thumb, red and pulsing while held */
.lerni-hide { display: none !important; }
/* Games: the ⭐ in the header, big answer buttons, and a track that doesn't sprawl */
.lerni-stars { min-height: 44px !important; font-size: 16px !important; flex-grow: 0 !important;
  min-width: 0 !important; white-space: nowrap; }
#lerni-earn { font-size: 16px; padding: 8px 12px !important; border-radius: 12px;
  background: var(--color-accent-soft); }
.lerni-question { cursor: pointer; }  /* a tap reads it aloud */
.lerni-question p { font-size: 22px; }
.lerni-question p:first-child { font-size: 16px; }  /* Question 2 of 5 · tap to hear */
.lerni-question p + p + p { font-size: 20px; }  /* a wrong answer's right answer and why */
#lerni-note p { font-size: 18px; }
.lerni-explore p { font-size: 18px; }  /* Want to find out more? (v3.36) */
.lerni-topic { min-height: 48px !important; font-size: 18px !important; }
body[data-lerni-hold] #lerni-next { opacity: 0.5; pointer-events: none; }  /* while it's said */
.lerni-choice, .lerni-go { min-height: 56px !important; font-size: 18px !important; }
/* the garage: your car big at the top, then tiles, 2 across on a phone */
#lerni-hero { text-align: center; font-size: 18px; }
.lerni-hero-car img, .lerni-hero-car svg { width: 100%; max-width: 480px; height: auto; }
.lerni-hero-name { font-size: 22px; }
.lerni-goal { margin: 8px auto 0; max-width: 480px; font-size: 16px; }
.lerni-bar { height: 12px; margin-top: 6px; border-radius: 6px;
  background: var(--border-color-primary); overflow: hidden; }
.lerni-bar span { display: block; height: 100%; background: #EF9F27; }
.lerni-tiles { display: grid !important; gap: 10px !important;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }
.lerni-tile { border: 1px solid var(--border-color-primary); border-radius: 12px;
  padding: 8px !important; justify-content: space-between !important; }
.lerni-card { display: flex; flex-direction: column; gap: 2px; font-size: 16px; }
.lerni-card img, .lerni-card svg { width: 100%; height: auto; }
.lerni-usd { font-size: 20px; font-weight: 700; }
.lerni-like, .lerni-card details { font-size: 14px; }
.lerni-buy { min-height: 48px !important; font-size: 16px !important; }
/* v4.19.2: what's new, a bright card at the top of Games */
.lerni-news { border: 2px solid #EF9F27; background: #FAEEDA; border-radius: 12px;
  padding: 10px !important; }
.lerni-news-line { color: #633806; font-size: 18px; font-weight: 600; }
/* v4.19: My cars as parking bays: dashed lines, and a car still to win as a grey outline */
.lerni-bays .lerni-tile { border: none; border-left: 2px dashed var(--border-color-primary);
  border-radius: 0; }
.lerni-outline img, .lerni-outline svg { filter: grayscale(1); opacity: 0.25; }
.lerni-outline b { color: var(--body-text-color-subdued); font-weight: 400; }
.lerni-spec { display: flex; justify-content: space-between; gap: 6px; }
.lerni-spec span:last-child { white-space: nowrap; }  /* "205 mph 🏆" stays on one line */
/* v4.17: a covered car is its dark shape (light in dark mode), with its day on the next one */
.lerni-covered img { filter: brightness(0); opacity: 0.75; }
.dark .lerni-covered img { filter: brightness(0) invert(1); opacity: 0.6; }
/* v4.23: the stat duel; your card's rows are buttons with what each stat means */
.lerni-duel-stat { min-height: 56px !important; font-size: 17px !important;
  white-space: pre-line !important; line-height: 1.3 !important; }
.lerni-duel-card { display: flex; flex-direction: column; gap: 2px; font-size: 16px;
  border: 1px solid var(--border-color-primary); border-radius: 12px; padding: 8px; }
.lerni-duel-card img, .lerni-duel-card svg { width: 100%; max-width: 280px; height: auto;
  align-self: center; }
.lerni-duel-down { align-items: center; justify-content: center; min-height: 110px;
  font-size: 18px; text-align: center; background: var(--background-fill-secondary); }
.lerni-duel-played { background: #FAEEDA; color: #633806; border-radius: 6px;
  padding: 2px 6px; font-weight: 600; }  /* the stat this round was played on */
.lerni-duel-ask p, .lerni-duel-line p { font-size: 18px; }  /* the question, result, and why */
.lerni-when { align-self: flex-start; margin-top: 2px; padding: 1px 8px; border-radius: 8px;
  font-size: 14px; background: var(--block-background-fill); }
.lerni-when.lerni-next { background: #e1f5ee; color: #085041; font-weight: 600; }
/* the race in a third of the screen: shrunk to fit, its shape kept, centred */
#lerni-track svg { width: 100%; max-width: 820px; max-height: 30dvh; display: block;
  margin: 0 auto; }
.lerni-mute { min-width: 44px; min-height: 44px; padding: 0 8px; font-size: 22px;
              border: none; background: none; cursor: pointer; }
/* MentalMap pictures (mapview.js): a tapped item lights up its links; the rest fades */
.lerni-map .lerni-node { cursor: pointer; }
.lerni-map svg.lerni-focus .lerni-node:not(.lerni-near) { opacity: 0.15; }
.lerni-map svg.lerni-focus line:not(.lerni-near) { opacity: 0.1; }
.lerni-map .lerni-picked circle { stroke: #222; stroke-width: 4; }
.lerni-map-reset { font-size: 13px; padding: 4px 10px; border-radius: 6px; margin-top: 4px; }
.lerni-talk { width: 120px !important; height: 120px !important; min-width: 0 !important;
  flex: none !important; border-radius: 50% !important; font-size: 17px !important;
  white-space: pre-line; line-height: 1.3; background: var(--button-primary-background-fill)
  !important; color: var(--button-primary-text-color) !important; touch-action: none;
  user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
.lerni-listening { background: #dc2626 !important; color: white !important;
  animation: lerni-pulse 1s ease-in-out infinite; }
@keyframes lerni-pulse { 50% { transform: scale(1.06); } }
"""

# Settings for the mounted app: no footer links (that hides the API
# page link), no saved runs in the browser, no MCP server, no monitoring,
# client-side rendering (no Node server), and no extra file paths served.
_MOUNT_OPTIONS = {
    "footer_links": [],
    "run_history": False,
    "mcp_server": False,
    "enable_monitoring": False,
    "ssr_mode": False,
    # No API schema or docs pages on either app.
    "app_kwargs": {"openapi_url": None, "docs_url": None, "redoc_url": None},
}


COINS_DIR = Path(__file__).parent / "coins"  # the Mint's coin images, in the repo


def _head(speech: bool) -> str:
    """The page's scripts, inlined so it loads nothing else: menu, map taps, Hold to talk."""
    from importlib.resources import files

    names = ["nav.js", "mapview.js", "race.js"] + (["talk.js"] if speech else [])
    return "".join(
        f"<script>{files('lerni.student.web').joinpath(n).read_text()}</script>" for n in names
    )


def _theme() -> gr.themes.Base:
    """Return a theme that uses only fonts already on the device."""
    return gr.themes.Base(font=_SYSTEM_FONTS, font_mono=_MONO_FONTS)


def write_ahead(
    races: Any, students: Any, morning: Any = None, wait: float = 0, ahead: int = AHEAD_RACES
) -> bool:
    """For each supervised student, today's plan (v3.44, once a day) and then ``ahead`` races'
    worth (v3.42; the night job asks for the day's, v4.16); never raises, so one bad night never
    stops the next. With ``wait``, waits up to that many seconds for the writes and says
    whether all are done."""
    try:
        players = [
            s.username
            for s in students.list_students()
            if s.kind is Kind.SUPERVISED and not s.archived
        ]
    except Exception as exc:  # noqa: BLE001 - a broken file never stops the server
        print(f"Writing races ahead skipped ({type(exc).__name__}).", flush=True)
        return False
    races.purge_ahead(date.today())  # yesterday's held questions go (logged when written)
    done = True  # every plan ran and every student has enough held
    for username in players:
        if morning is not None:  # first, so the races written next can use its steps
            try:
                done = morning(username) is not False and done  # False: it failed, try again
            except Exception as exc:  # noqa: BLE001 - the races are still written (review)
                print(f"Morning plan skipped for one ({type(exc).__name__}).", flush=True)
                done = False
        try:  # one student's broken file never stops the others'
            writing = races.prefill(username, supervised=True, races=ahead)
            if ahead > AHEAD_RACES and getattr(races, "reading", None):  # the night: 1st passage
                races.reading.prefill(username, True, date.today(), started=FIRST_RACE)
            if wait:  # the night's tries: wait, then check what's held
                writing.wait(wait)
                done = races.ready(username, ahead) and done
        except Exception as exc:  # noqa: BLE001
            print(f"Writing races ahead skipped for one ({type(exc).__name__}).", flush=True)
            done = False
    return done


def night_tries(races: Any, students: Any, morning: Any = None, wait: Any = time.sleep) -> None:
    """The night job (v4.16): the plan and the day's races, tried again every half hour until
    12:00 while something failed; each try skips what's done (a plan that ran, races held)."""
    for n in range(NIGHT_TRIES):
        if n:
            wait(RETRY_SECONDS)
        if write_ahead(races, students, morning, wait=WAIT_SECONDS, ahead=NIGHT_RACES):
            return  # all written: no more tries tonight


def build_app(
    *,
    data_root: Path | None = None,
    chat_model: ChatModel | None = None,
    supervised_chat_model: ChatModel | None = None,
    tagger: Tagger | None = None,
    uploader: Uploader | None = None,
    label: str = "",
    version: str = "",
    speech: Speech | None = None,
    usage: Usage | None = None,
    quizzer: Quizzer | None = None,
    embedder: Embedder | None = None,
) -> FastAPI:
    """Build the server: the sign-in page and the app at ``/app/``.

    Args:
        data_root: The home server's data folder; defaults to ``$LERNI_STUDENT_DATA``
            or ``~/.lerni/student``.
        chat_model: Claude behind an adapter for Ask Lerni; ``None`` turns it off.
        supervised_chat_model: Ask Lerni's model for supervised students (v4.27); ``None``
            uses ``chat_model``.
        tagger: Claude behind an adapter for the map; ``None`` leaves maps unchanged
            (exchanges are still logged).
        uploader: Claude behind an adapter for Upload; ``None`` turns it off.
        label: Shown on every page, e.g. ``"Development"``; empty for production.
        version: Which code is running, shown small on the sign-in page.
        speech: Speech to text and back for Hold to talk; ``None`` turns it off.
        usage: Claude usage, for the educators' warning; ``None`` shows none.
        quizzer: Claude behind an adapter for race questions; ``None`` turns races off.
        embedder: Local embeddings for race checks by meaning; ``None`` leaves words only.
    """
    root = data_root or default_data_dir()
    students = StudentStore(root)
    signin = SignIn(students, load_secret(root))
    # our own server; we turn off its docs pages too
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    add_signin_routes(app, signin, label, version)

    @app.middleware("http")
    async def on_every_request(request: Request, call_next: Any) -> Any:
        # Gradio's own limit doesn't apply when it's mounted, so uploads are checked here
        if request.url.path.endswith("/gradio_api/upload"):
            size = request.headers.get("content-length", "")
            if not size.isdigit() or int(size) > MAX_UPLOAD_REQUEST:
                return PlainTextResponse(
                    "That file is too big (the limit is 5 MB).", status_code=413
                )
        response = await call_next(request)
        if response.headers.get("content-type", "").startswith("text/html"):
            # pages are never reused after an update; Safari kept an old script otherwise
            response.headers["Cache-Control"] = "no-store"
        return response

    def current_user(request: Request) -> str | None:
        # runs on every request: no valid cookie, no access
        viewer = signin.viewer_from_cookie(request.cookies.get(cookie_name(label)))
        return viewer.username if viewer else None

    maps, log = MapStore(root), ConversationLog(root)
    ledger = Ledger(root)  # race questions' events (v4.17.3)
    points, garage = PointsStore(root), Garage(root)

    @app.get("/cars/{car_id}")
    def car_picture(car_id: str, request: Request) -> Any:
        # a picture only for someone signed in, and only for a car in the garage
        if current_user(request) is None:
            return RedirectResponse("/signin", status_code=303)
        path = garage.picture(car_id)
        if path is None or not path.is_file():
            return PlainTextResponse("Not found.", status_code=404)
        return FileResponse(path, headers={"Cache-Control": "private, max-age=86400"})

    @app.get("/coins/{name}")
    def coin_picture(name: str) -> Any:
        # public-domain United States Mint images in the repo (web/coins/): only these four
        path = COINS_DIR / f"{name}.png"
        if name not in COINS or not path.is_file():
            return PlainTextResponse("Not found.", status_code=404)
        return FileResponse(
            path, media_type="image/png", headers={"Cache-Control": "public, max-age=86400"}
        )

    @app.get("/sounds/{name}")
    def race_sound(name: str, request: Request) -> Any:
        # the admin's own clips, kept out of the repo: only the race's names, only signed in
        if current_user(request) is None:
            return RedirectResponse("/signin", status_code=303)
        path = root / "sounds" / f"{name}.mp3"
        if name not in SOUNDS or not path.is_file():
            return PlainTextResponse("Not found.", status_code=404)
        return FileResponse(
            path,
            media_type="audio/mpeg",  # revalidated, so a swapped clip plays
            headers={"Cache-Control": "private, no-cache"},
        )

    guidance = GuidanceStore(root)  # the educator's ticked notes (v4.9)
    # Spelling (v4.10): the class list and Lerni's words, written by the race's small model
    spelling = SpellingDesk(SpellingStore(root), maps, writer=quizzer, speech=speech)
    races = (
        RaceDesk(
            quizzer,
            maps,
            points,
            ConceptStore(root),
            results=ResultsLog(root),
            checker=quizzer,  # the same small model answers each question blind
            garage=garage,
            grader=quizzer,  # and grades bonus answers
            log=log,  # a worrying bonus answer is kept where Chat's are
            ledger=ledger,  # every question's life, for learning from the data (v4.17.3)
            speech=speech,  # reads questions aloud
            embedder=embedder,  # rewordings and set-asides by meaning
            bank=BankStore(root),  # the educator's ratings steer each write (v4.5)
            ahead=AheadStore(root),  # held questions survive a restart (v4.6.1)
            guidance=guidance,
        )  # and the educator's ticked notes (v4.9)
        if quizzer is not None
        else None
    )
    if quizzer is not None:  # Lerni sorts goals with no area after each save, and once now
        sorter = AreaSorter(quizzer, maps)
        maps.after_change = sorter.sort
        threading.Thread(
            target=lambda: [
                sorter.sort(s.username) for s in students.list_students() if not s.archived
            ],
            daemon=True,
        ).start()
    suggestions = SuggestionStore(root)  # the morning plan (v3.44)
    if races is not None:
        races.suggestions = suggestions
        # typed questions in races (v4.11): spelling words (with the voice) and blocks
        races.sources = {"spell": spelling, "picture": PicturesDesk(PicturesStore(root), maps)}
        # reading races (v4.13): passages from the educator's sources, by the same small model
        races.reading = ReadingDesk(ReadingStore(root), maps, writer=quizzer, log=log,
                                    ledger=ledger)
        races.sources["read"] = races.reading  # its order and open answers are typed slots
        # writing races (v4.14): a paragraph after the reading race; misspellings to Spelling
        races.writing = WritingDesk(WritingStore(root), writer=quizzer, spelling=spelling, log=log)

    def morning(username: str) -> bool:  # once a day per student; best effort inside
        today = date.today()
        if quizzer is None or races is None:
            return True  # nothing to plan with
        if not suggestions.ran_today(username, today):
            run_morning(
                username, quizzer, maps, races.concepts, suggestions, today, guidance, embedder
            )  # the bridges' shortlist by meaning (v4.16)
        return suggestions.ran_today(username, today)  # False: failed, tried again later

    # production only (a labelled server is development): a restart loses held questions
    if races is not None and not label:

        def nights() -> None:  # and the night job each day, once the home internet is back
            while True:
                time.sleep(seconds_until(WRITE_HOUR, datetime.now()))
                night_tries(races, students, morning)

        def midnights() -> None:  # yesterday's held items go as their day ends
            while True:
                time.sleep(seconds_until(PURGE_HOUR, datetime.now()))
                races.purge_ahead(date.today())  # never raises

        # in the background: the morning call takes a minute, and the server starts now
        threading.Thread(target=write_ahead, args=(races, students, morning), daemon=True).start()
        threading.Thread(target=nights, daemon=True).start()
        threading.Thread(target=midnights, daemon=True).start()

    def plays(username: str) -> bool:  # supervised students and educators earn ⭐
        try:
            student = students.get(username)
        except AccountError:
            return False
        return student.kind is Kind.SUPERVISED or student.educator

    keeper = MapKeeper(maps, tagger, log, points=points, earns=plays)
    keeper.suggestions = suggestions  # Chat hears the connections the educator ticked
    educator_chats = EducatorChats(chat_model, maps, log) if chat_model else None
    if educator_chats is not None:
        educator_chats.suggestions = suggestions  # it sees what's waiting
        educator_chats.guidance = guidance  # and the notes, levels, and bank to save ticks to
        educator_chats.concepts = races.concepts if races is not None else ConceptStore(root)
        educator_chats.bank = races.bank if races is not None else BankStore(root)
        educator_chats.checker = quizzer  # answer keys are checked blind (v4.9)
    conversations = (
        Conversations(
            chat_model,
            context=keeper.context,
            on_exchange=keeper.after,
            spoken=speech is not None,
            supervised_model=supervised_chat_model,
        )
        if chat_model
        else None
    )
    view = build_main_view(
        signin,
        students,
        maps,
        conversations,
        uploader=uploader,
        feedback=FeedbackStore(root),
        label=label,
        speech=speech,
        educator_chats=educator_chats,
        usage=usage,
        points=points,
        races=races,
        garage=garage,
        spelling=spelling,
    )
    mounted = gr.mount_gradio_app(
        app,
        view,
        path=APP_PATH,
        auth_dependency=current_user,
        theme=_theme(),
        css=_CSS,
        head=_head(speech is not None) + icon_head(label),  # the home-screen icon too
        **_MOUNT_OPTIONS,
    )
    # Gradio refuses file paths outside its upload folder only once launched; mounted apps never are
    view.has_launched = True
    return mounted
