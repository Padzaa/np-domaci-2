from cijene import izaberi_obracun
from obavjestenja import MonitorTacnosti, email, slack, sms

# Scenarij A - Observer
monitor = MonitorTacnosti(prag=0.85)
for kanal in (email, slack, sms):
    monitor.pretplati(kanal)

monitor.prijavi_tacnost("klasifikator-v1", 0.91)  # iznad praga - ništa se ne šalje
monitor.prijavi_tacnost("klasifikator-v1", 0.78)  # ispod praga - sva tri kanala

# Scenarij C - Strategy (obračun se bira u toku rada, npr. po tipu korisnika)
print()
for tip_korisnika in ("standardna", "studentska", "akcijska", "vip"):
    obracun = izaberi_obracun(tip_korisnika)
    print(f"{tip_korisnika:<11} 100.00 EUR -> {obracun(100.0):.2f} EUR")
