"""Scenarij A - Observer: kanali se pretplate, monitor ih obavijesti kad tačnost padne ispod praga."""
from typing import Callable

Pretplatnik = Callable[[str], None]


class MonitorTacnosti:
    def __init__(self, prag: float) -> None:
        self._prag = prag
        self._pretplatnici: list[Pretplatnik] = []

    def pretplati(self, pretplatnik: Pretplatnik) -> None:
        self._pretplatnici.append(pretplatnik)

    def prijavi_tacnost(self, model: str, tacnost: float) -> None:
        if tacnost >= self._prag:
            return
        poruka = f"Tačnost modela '{model}' je {tacnost:.0%}, ispod praga {self._prag:.0%}"
        for pretplatnik in self._pretplatnici:
            pretplatnik(poruka)


# Kanali su obične funkcije - u pravom sistemu bi tu bio SMTP, Slack webhook, SMS API.
def email(poruka: str) -> None:
    print(f"[e-pošta] {poruka}")


def slack(poruka: str) -> None:
    print(f"[Slack]   {poruka}")


def sms(poruka: str) -> None:
    print(f"[SMS]     {poruka}")
