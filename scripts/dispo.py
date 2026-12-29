#!/usr/bin/env python3
"""Écrit dispo.json à partir de créneaux occupés lus sur l'entrée standard.

Une ligne par rendez-vous de l'agenda : "AAAA-MM-JJ HH:MM HH:MM". Aucun nom ni lieu.
Niveaux publiés : L (libre), C (déjà un peu pris), X (très pris).
"""
import datetime as dt, json, sys

FERIES = {"2027-01-01", "2027-03-29", "2027-05-01", "2027-05-06", "2027-05-08", "2027-05-17",
          "2027-07-14", "2027-08-15", "2027-11-01", "2027-11-11", "2027-12-25"}
DEMI = (("am", 8 * 60 + 30, 12 * 60 + 30), ("pm", 13 * 60 + 30, 18 * 60))
MARGE = 30  # minutes de trajet avant et après

def minutes(h):
    a, b = h.split(":")
    return int(a) * 60 + int(b)

occupe = {}
for ligne in sys.stdin:
    if ligne.strip():
        jour, debut, fin = ligne.split()
        occupe.setdefault(jour, []).append((minutes(debut) - MARGE, minutes(fin) + MARGE))

def niveau(jour, d, f):
    pris = set()
    for a, b in occupe.get(jour, []):
        pris.update(range(max(a, d), min(b, f)))
    part = len(pris) / (f - d)
    # la marge de trajet seule ne suffit pas à marquer une demi-journée
    return "L" if part <= 0.15 else "C" if part < 0.6 else "X"

auj = dt.date.today()
fin = auj + dt.timedelta(days=25 - (auj + dt.timedelta(days=25)).weekday() + 4)
jours, j = [], auj + dt.timedelta(days=1)
while j <= fin:
    s = j.isoformat()
    if j.weekday() < 5 and s not in FERIES:
        jours.append({"date": s, **{n: niveau(s, d, f) for n, d, f in DEMI}})
    j += dt.timedelta(days=1)
json.dump({"maj": auj.isoformat(), "jours": jours}, sys.stdout, separators=(",", ":"))
