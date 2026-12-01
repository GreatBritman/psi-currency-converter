"""Окно конвертера."""

import queue
import threading
from datetime import date

import customtkinter as ctk

from .cache import Cache
from .conversion import convert, format_amount, format_rate
from .errors import InputError, NoRates, SourceError, UnknownCurrency
from .models import BASE_CURRENCY, BASE_NAME
from .service import RateService
from .validation import parse_amount, parse_date

POLL_MS = 80
PLACEHOLDER = "—"
ERROR = ("#b42318", "#ff8a80")
NOTICE = ("#8a5a00", "#ffcc66")
NORMAL = ("gray25", "gray75")
ACTIVE = ("#2f6fb2", "#1f6aa5")
DISABLED = ("gray75", "gray30")


class App(ctk.CTk):
    def __init__(self, service=None, today=date.today):
        super().__init__()
        self.service = service or RateService(Cache())
        self._today = today
        self._table = None
        self._requested = None
        self._job = 0
        self._answers = queue.Queue()

        self.title("Конвертер валют")
        self.geometry("520x560")
        self.resizable(False, False)
        self._build()
        self.load()
        self._timer = self.after(POLL_MS, self._poll)

    # --- построение окна --------------------------------------------------

    def _build(self):
        ctk.CTkLabel(self, text="Конвертер валют",
                     font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(20, 12))
        form = ctk.CTkFrame(self, fg_color="transparent")
        form.pack(padx=30, fill="x")
        form.columnconfigure(1, weight=1)

        self.amount = ctk.CTkEntry(form, placeholder_text="Например, 100")
        self.source = ctk.CTkOptionMenu(form, values=[], command=self._changed)
        self.target = ctk.CTkOptionMenu(form, values=[], command=self._changed)
        self.day = ctk.CTkEntry(form)
        self.day.insert(0, f"{self._today():%d.%m.%Y}")
        rows = (("Сумма", self.amount), ("Из валюты", self.source),
                ("В валюту", self.target), ("Дата курса", self.day))
        for index, (caption, widget) in enumerate(rows):
            ctk.CTkLabel(form, text=caption, width=90, anchor="w").grid(
                row=index, column=0, pady=5, sticky="w")
            widget.grid(row=index, column=1, pady=5, sticky="ew")
        self.swap_button = ctk.CTkButton(form, text="⇅", width=40, command=self.swap)
        self.swap_button.grid(row=1, column=2, rowspan=2, padx=(8, 0), sticky="ns", pady=5)
        self.load_button = ctk.CTkButton(form, text="Загрузить", width=90, command=self.load)
        self.load_button.grid(row=3, column=2, padx=(8, 0))
        for menu in (self.source, self.target):
            menu.set(PLACEHOLDER)

        self.button = ctk.CTkButton(self, text="Конвертировать", height=40,
                                    command=self.convert)
        self.button.pack(padx=30, pady=(16, 8), fill="x")
        self.result = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=24, weight="bold"),
                                   wraplength=460)
        self.result.pack(pady=(4, 0))
        self.detail = ctk.CTkLabel(self, text="", text_color=NORMAL)
        self.detail.pack()
        self.info = ctk.CTkLabel(self, text="", wraplength=460, text_color=NORMAL)
        self.info.pack(pady=(8, 0))
        self.message = ctk.CTkLabel(self, text="", wraplength=460)
        self.message.pack(pady=(6, 4))
        self.cache_button = ctk.CTkButton(self, command=self.use_cache)

        self.amount.bind("<KeyRelease>", self._changed)
        self.day.bind("<KeyRelease>", self._changed)
        self.day.bind("<Return>", lambda _event: self.load())
        self.amount.bind("<Return>", lambda _event: self.convert())
        self._refresh()

    # --- загрузка ---------------------------------------------------------

    def load(self):
        """Запросить курс в фоне, не блокируя окно."""
        try:
            day = parse_date(self.day.get())
        except InputError as error:
            self._fail(str(error))
            return
        self._job += 1
        self._table = None
        self._clear_result()
        self._hide_cache_button()
        self._say("Загрузка курса…", NORMAL)
        self.info.configure(text="")
        self._refresh()
        threading.Thread(target=self._work, args=(self._job, day), daemon=True).start()

    def _work(self, job, day):
        try:
            answer = self.service.load(day)
        except SourceError as error:
            answer = error
        except Exception as error:  # поток не должен умереть молча
            answer = SourceError(f"Непредвиденная ошибка загрузки: {error}")
        self._answers.put((job, day, answer))

    def _poll(self):
        while not self._answers.empty():
            job, day, answer = self._answers.get()
            if job == self._job:  # ответы на прежние запросы не применяются
                self._apply(day, answer)
        self._timer = self.after(POLL_MS, self._poll)

    def destroy(self):
        self.after_cancel(self._timer)
        super().destroy()

    def _apply(self, day, answer):
        if isinstance(answer, SourceError):
            self._fail(str(answer))
            if not isinstance(answer, NoRates):
                self._offer_cache()
            return
        self._show_table(answer, day)

    def _offer_cache(self):
        cached = self.service.cached()
        if cached:
            self.cache_button.configure(text=f"Использовать курс от {cached.date:%d.%m.%Y}")
            self.cache_button.pack(pady=4)
        self.load_button.configure(text="Повторить")

    def use_cache(self):
        cached = self.service.cached()
        self._hide_cache_button()
        if cached:
            self._show_table(cached, cached.date)
        else:
            self._fail("Сохранённый курс не найден.")

    def _hide_cache_button(self):
        self.cache_button.pack_forget()
        self.load_button.configure(text="Загрузить")

    def _show_table(self, table, requested):
        self._table = table
        self._requested = requested
        missing = []
        for menu, default in ((self.source, "EUR"), (self.target, BASE_CURRENCY)):
            menu.configure(values=[self._label(c) for c in table.currencies])
            code = self._code(menu) or default
            if code in table.currencies:
                menu.set(self._label(code))
            else:
                missing.append(code)
                menu.set(PLACEHOLDER)
        self.info.configure(
            text=f"Курс на {table.date:%d.%m.%Y}. Источник: {table.source}")
        note = self._note(table, requested)
        if missing:
            note += (f" Нет курса {', '.join(missing)} на эту дату, "
                     "выберите другую валюту.")
        self._say(note.strip(), NOTICE if note else NORMAL)
        self._refresh()

    @staticmethod
    def _note(table, requested):
        parts = []
        if table.from_cache:
            parts.append(f"Нет связи: используется сохранённый курс от {table.date:%d.%m.%Y}, "
                         f"получен {table.fetched_at:%d.%m.%Y %H:%M}.")
        elif table.date != requested:
            parts.append(f"На {requested:%d.%m.%Y} курс не опубликован, взят последний "
                         f"доступный: {table.date:%d.%m.%Y}.")
        if table.effective_from < table.date:
            parts.append(f"Новый курс на этот день не устанавливался: действует курс "
                         f"от {table.effective_from:%d.%m.%Y}.")
        return " ".join(parts)

    # --- расчёт -----------------------------------------------------------

    def convert(self):
        if self.button.cget("state") == "disabled":
            return
        self._clear_result()
        source, target = self._code(self.source), self._code(self.target)
        try:
            amount = parse_amount(self.amount.get())
            if parse_date(self.day.get()) != self._requested and not self._table.from_cache:
                raise InputError("Дата изменена. Нажмите «Загрузить».")
            value = convert(amount, source, target, self._table)
            unit = convert(1, source, target, self._table)
        except (InputError, UnknownCurrency) as error:
            self._say(str(error), ERROR)
            return
        self._say(note := self._note(self._table, self._requested),
                  NOTICE if note else NORMAL)
        self.result.configure(
            text=f"{format_amount(amount)} {source} = {format_amount(value)} {target}")
        self.detail.configure(text=f"1 {source} = {format_rate(unit)} {target}")

    def swap(self):
        source, target = self.source.get(), self.target.get()
        self.source.set(target)
        self.target.set(source)
        self._changed()

    # --- состояние окна ---------------------------------------------------

    def _label(self, code):
        name = BASE_NAME if code == BASE_CURRENCY else self._table.rates[code].name
        return f"{code} · {name}"

    @staticmethod
    def _code(menu):
        text = menu.get()
        return None if text == PLACEHOLDER else text.split(" ")[0]

    def _changed(self, _value=None):
        self._clear_result()
        self._refresh()

    def _refresh(self):
        ready = (self._table is not None and self.amount.get().strip()
                 and self.day.get().strip()
                 and self._code(self.source) and self._code(self.target))
        self.button.configure(state="normal" if ready else "disabled",
                              fg_color=ACTIVE if ready else DISABLED)

    def _clear_result(self):
        self.result.configure(text="")
        self.detail.configure(text="")

    def _say(self, text, color):
        self.message.configure(text=text, text_color=color)

    def _fail(self, text):
        self._clear_result()
        self._say(text, ERROR)
        self._refresh()


def main():
    App().mainloop()
