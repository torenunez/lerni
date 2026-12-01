"""The stat duel's screen (v4.23): built inside the Games tab, all rules in ``duel.py``.

Games hides its own body while a duel is open and shows it again on Back. A supervised
student hears each question, and what was right after each answer.
"""

from __future__ import annotations

import base64
import html
import json
import time
from collections.abc import Callable
from typing import Any

import gradio as gr

from lerni.student.duel import BY_KEY, ROUNDS, STATS, Duel, DuelDesk, say, value
from lerni.student.garage import Car
from lerni.student.points import PointsStore
from lerni.student.signin import Role, Viewer
from lerni.student.voice import Speech, SpeechUnavailable, for_speaking
from lerni.student.web.accounts import PRIVATE
from lerni.student.web.ask import MAX_AT_ONCE

TYPED_MAX = 12  # "0.5 s" or "1200 hp" with room to spare
# iPad Safari: a number pad for answers, with no autocorrect
NUMBER_PAD = (
    "() => { const f = document.querySelector("
    "'#lerni-duel-typed textarea, #lerni-duel-typed input');"
    " f?.setAttribute('inputmode', 'decimal'); f?.setAttribute('autocorrect', 'off'); }"
)


def bot_html(d: Duel | None, theirs: Car | None, picture: Callable[[Car], str]) -> str:
    """The bot's card: face down until a stat is picked, then its stats, the played one
    marked as winning or losing."""
    if d is None or theirs is None or not d.stat:  # no peeking before the pick
        return '<div class="lerni-duel-card lerni-duel-down">🃏<br>The bot\'s card</div>'
    rows = "".join(  # all 3 stats, the played one highlighted
        f'<div class="lerni-spec{" lerni-duel-played" if s.key == d.stat else ""}">'
        f"<span>{s.label}</span><span>{say(s, value(theirs, s.key))}</span></div>"
        for s in STATS
    )
    return (
        f'<div class="lerni-duel-card"><small>The bot\'s card</small>{picture(theirs)}'
        f"<b>{html.escape(theirs.name)}</b>{rows}</div>"
    )


def outcome(d: Duel, mine: Car, theirs: Car) -> str:
    """This round's result, in words: "Your 0–60 wins! 3.0 s beats 3.4 s."."""
    stat = BY_KEY[d.stat]
    m, t = say(stat, value(mine, d.stat)), say(stat, value(theirs, d.stat))
    if m == t:  # same number shown: nobody scores
        return f"A tie! Both are {m}."
    won = (value(mine, d.stat) > value(theirs, d.stat)) == stat.higher_wins  # 0–60: fewer wins
    return (
        f"Your {stat.label} wins! {m} beats {t}."
        if won
        else f"The bot wins this one: {t} beats {m}."
    )


def finish(d: Duel) -> str:
    """The end of a duel: who won, and the maths."""
    head = (
        f"🏆 You won {d.you} to {d.bot}!"
        if d.you > d.bot
        else f"The bot won {d.bot} to {d.you}. Next time!"
        if d.bot > d.you
        else f"A draw, {d.you} to {d.bot}!"
    )
    return f"### {head}\n{sum(d.log)} of {ROUNDS} right · +{d.stars} ⭐"


class DuelPanel:
    """The duel's components; ``wire`` connects them once Games' refresh exists."""

    def __init__(
        self,
        duels: DuelDesk,
        points: PointsStore,
        viewer_of: Callable[[gr.Request], Viewer | None],
        header_stars: gr.Markdown,
        games_body: gr.Column,
        start_btn: gr.Button,
        picture: Callable[[Car], str],
        speech: Speech | None = None,
    ) -> None:
        self.duels, self.points, self.viewer_of = duels, points, viewer_of
        self.header_stars, self.games_body, self.start_btn = header_stars, games_body, start_btn
        self.picture, self.speech = picture, speech
        with gr.Column(visible=False, elem_classes="lerni-duel") as self.panel:
            self.score = gr.Markdown()  # round and score
            self.mine = gr.HTML(padding=False)  # your card's picture and name
            self.stats = [gr.Button(elem_classes="lerni-duel-stat") for _ in STATS]
            self.bot = gr.HTML(padding=False)  # face down until the pick
            self.result = gr.Markdown(elem_classes="lerni-duel-line")
            self.ask = gr.Markdown(elem_classes="lerni-duel-ask")
            # a meaning question has 3 buttons, "who wins" 2; maths is typed below
            self.choices = [gr.Button(visible=False, elem_classes="lerni-choice") for _ in range(3)]
            with gr.Row(visible=False, elem_classes="lerni-type") as self.typed_row:
                self.typed = gr.Textbox(
                    show_label=False,
                    lines=1,
                    max_lines=1,
                    container=False,
                    max_length=TYPED_MAX,
                    scale=4,
                    elem_id="lerni-duel-typed",
                )
                self.check = gr.Button("Check", variant="primary", scale=1, min_width=80)
            self.note = gr.Markdown(elem_classes="lerni-duel-line")  # right or not, and why
            self.next = gr.Button("Next round", variant="primary", elem_classes="lerni-go")
            self.again = gr.Button("Duel again", variant="primary", elem_classes="lerni-go")
            self.back = gr.Button("Back to Games", size="sm")
        self.ref = gr.State(("", 0))  # the duel id and round on screen
        # its own clip: the race's is muted after any tap that moves a race on
        self.clip = gr.Textbox(elem_classes="lerni-hide", container=False)
        self.outputs = [  # view() returns one update per item, in this order
            self.panel,
            self.games_body,
            self.header_stars,
            self.score,
            self.mine,
            *self.stats,
            self.bot,
            self.result,
            self.ask,
            *self.choices,
            self.typed_row,
            self.typed,
            self.note,
            self.next,
            self.again,
            self.ref,
        ]

    def view(self, viewer: Viewer | None, d: Duel | None, line: str = "") -> list[Any]:
        """Every output, in order, for the duel as it stands (None: the duel is closed)."""
        if viewer is None or d is None:  # closed: Games comes back
            return [
                gr.update(visible=False),
                gr.update(visible=True),
                *(gr.update() for _ in self.outputs[2:-1]),
                ("", 0),
            ]
        stars = f"⭐ {self.points.get(viewer.username).balance}"  # the header, after a ⭐
        if d.done:  # the finish: the score, the maths, and Duel again
            return [
                gr.update(visible=True),
                gr.update(visible=False),
                stars,
                finish(d),
                "",
                *(gr.update(visible=False) for _ in self.stats),
                "",
                "",
                "",
                *(gr.update(visible=False) for _ in self.choices),
                gr.update(visible=False),
                gr.update(),
                line,
                gr.update(visible=False),
                gr.update(visible=True),
                (d.id, d.n),
            ]
        mine, theirs = self.duels.cars(d)
        asked, answered = d.q is not None, bool(d.given)  # the round's 3 steps: pick, ask, answer
        stat_ups = []
        for s in STATS:  # your card's rows are the buttons: value and what it means
            v = value(mine, s.key)
            stat_ups.append(
                gr.update(
                    visible=True,
                    value=f"{s.label} · {say(s, v) if v else '—'}\n{s.means}",
                    interactive=not asked and bool(v),  # an unknown stat can't be played
                    variant="primary" if s.key == d.stat else "secondary",
                )
            )
        choices = d.q.choices if asked and not answered else ()  # gone once answered
        typed = asked and not answered and not d.q.choices
        last = d.n == ROUNDS - 1  # its Next says "Who won?"
        return [
            gr.update(visible=True),
            gr.update(visible=False),
            stars,
            f"**Round {d.n + 1} of {ROUNDS}** · You {d.you} · Bot {d.bot}",
            f'<div class="lerni-duel-card"><small>Your card</small>{self.picture(mine)}'
            f"<b>{html.escape(mine.name)}</b></div>",
            *stat_ups,
            bot_html(d, theirs, self.picture),
            outcome(d, mine, theirs) if asked else "Tap the stat you think wins.",
            f"**{d.q.prompt}**" if asked else "",
            *(
                gr.update(visible=i < len(choices), value=choices[i] if i < len(choices) else "")
                for i in range(len(self.choices))
            ),
            gr.update(visible=typed),
            gr.update(value="") if typed else gr.update(),
            line,
            gr.update(visible=answered, value="Who won?" if last else "Next round"),
            gr.update(visible=False),
            (d.id, d.n),
        ]

    def said(self, d: Duel | None) -> str:
        """The note after an answer: right or not, how it's worked out, and the ⭐."""
        if d is None or d.q is None or not d.given:
            return ""
        if d.right:
            star = " +1 ⭐" if d.star else ""  # none once today's duel ⭐ are all won
            return f"✅ Right!{star} {d.q.why}"
        return f"Not quite: it's **{d.q.answer}**. {d.q.why}"

    def voice(self, text: str, viewer: Viewer | None) -> Any:
        """``text`` spoken for a supervised student, as a clip for talk.js; else nothing."""
        if not text or self.speech is None or viewer is None or viewer.role is not Role.SUPERVISED:
            return gr.update()
        spoken = text.replace("0–60", "zero to sixty").replace("**", "")  # said as words
        try:
            audio = self.speech.speak(for_speaking(spoken))
        except SpeechUnavailable:
            return gr.update()  # the words are on screen either way
        if not audio:
            return gr.update()
        return json.dumps([time.monotonic(), base64.b64encode(audio).decode()])

    def wire(self, refresh: Callable[..., list[Any]], games_outputs: list[Any]) -> None:
        """Connect the buttons; Back also redraws Games through its own ``refresh``."""
        duels, run = self.duels, {"concurrency_limit": MAX_AT_ONCE, **PRIVATE}

        def on_start(request: gr.Request) -> list[Any]:
            viewer = self.viewer_of(request)
            d = duels.start(viewer.username) if viewer else None  # None: no car to play yet
            return self.view(viewer, d)

        def on_stat(i: int) -> Callable[..., list[Any]]:
            def handler(ref: tuple[str, int], request: gr.Request) -> list[Any]:
                viewer = self.viewer_of(request)
                d = duels.pick(viewer.username, ref[0], ref[1], STATS[i].key) if viewer else None
                return self.view(viewer, d)

            return handler

        def on_answer(given: str, ref: tuple[str, int], request: gr.Request) -> list[Any]:
            viewer = self.viewer_of(request)
            d = duels.answer(viewer.username, ref[0], ref[1], given) if viewer else None
            return self.view(viewer, d, self.said(d))

        def on_choice(i: int) -> Callable[..., list[Any]]:
            def handler(ref: tuple[str, int], request: gr.Request) -> list[Any]:
                viewer = self.viewer_of(request)
                d = duels.current(viewer.username) if viewer else None
                if d is None or d.q is None or i >= len(d.q.choices):
                    return self.view(viewer, d)  # an old screen: as it stands
                return on_answer(d.q.choices[i], ref, request)

            return handler

        def on_next(ref: tuple[str, int], request: gr.Request) -> list[Any]:
            viewer = self.viewer_of(request)
            return self.view(viewer, duels.next(viewer.username, *ref) if viewer else None)

        def on_back(request: gr.Request) -> list[Any]:
            viewer = self.viewer_of(request)
            if viewer is not None:
                duels.drop(viewer.username)
            return self.view(viewer, None)

        def hear_question(request: gr.Request) -> Any:
            viewer = self.viewer_of(request)
            d = duels.current(viewer.username) if viewer else None
            return self.voice(d.q.prompt if d and d.q and not d.given else "", viewer)

        def hear_note(request: gr.Request) -> Any:
            viewer = self.viewer_of(request)
            d = duels.current(viewer.username) if viewer else None
            return self.voice(self.said(d), viewer)

        for trigger in (self.start_btn.click, self.again.click):
            trigger(on_start, None, self.outputs, **run)
        for i, button in enumerate(self.stats):  # the question shows, then is read
            button.click(on_stat(i), self.ref, self.outputs, **run).then(
                hear_question, None, self.clip, **PRIVATE
            ).then(None, js=NUMBER_PAD)
        for i, button in enumerate(self.choices):
            button.click(on_choice(i), self.ref, self.outputs, **run).then(
                hear_note, None, self.clip, **PRIVATE
            )
        for trigger in (self.check.click, self.typed.submit):  # Check, or Return
            trigger(on_answer, [self.typed, self.ref], self.outputs, **run).then(
                hear_note, None, self.clip, **PRIVATE
            )
        self.next.click(on_next, self.ref, self.outputs, **run)
        self.clip.change(None, self.clip, None, js="""(v) => {
            if (window.lerniSound?.() !== false) window.lerniTalk?.say(v); }""")  # Sound on
        self.back.click(on_back, None, self.outputs, **run).then(
            refresh, None, games_outputs, **run
        )
