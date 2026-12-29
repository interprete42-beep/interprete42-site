#!/usr/bin/env python3
"""Lit l'agenda (adresse secrète iCal dans ICS_URL) et écrit les créneaux occupés.

Sortie : "AAAA-MM-JJ HH:MM HH:MM", sans nom ni lieu, à passer à dispo.py.
Rien de l'agenda ne doit apparaître dans les journaux : le dépôt est public.
"""
import datetime as dt, os, sys, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

import icalendar
import recurring_ical_events

PARIS = ZoneInfo("Europe/Paris")

def creneaux(ics, debut, fin, moi=""):
    cal = icalendar.Calendar.from_ical(ics)
    for e in recurring_ical_events.of(cal).between(debut, fin):
        if str(e.get("STATUS", "")).upper() == "CANCELLED" or str(e.get("TRANSP", "")).upper() == "TRANSPARENT":
            continue
        if "vacances" in str(e.get("SUMMARY", "")).lower():
            continue
        invites = e.get("ATTENDEE", [])
        invites = invites if isinstance(invites, list) else [invites]
        if moi and any(str(a).lower() == "mailto:" + moi and a.params.get("PARTSTAT") == "DECLINED" for a in invites):
            continue
        a = e["DTSTART"].dt
        b = e["DTEND"].dt if "DTEND" in e else a + (e["DURATION"].dt if "DURATION" in e else dt.timedelta())
        if not isinstance(a, dt.datetime):  # journées entières
            j = a
            while j < max(b, a + dt.timedelta(days=1)):
                yield f"{j} 08:30 18:00"
                j += dt.timedelta(days=1)
            continue
        a = a.astimezone(PARIS) if a.tzinfo else a.replace(tzinfo=PARIS)
        b = b.astimezone(PARIS) if b.tzinfo else b.replace(tzinfo=PARIS)
        j = a.date()
        while j <= b.date():
            d = a.strftime("%H:%M") if j == a.date() else "00:00"
            f = b.strftime("%H:%M") if j == b.date() else "23:59"
            if f > d:
                yield f"{j} {d} {f}"
            j += dt.timedelta(days=1)

def main():
    url = os.environ["ICS_URL"].strip()
    try:
        ics = urllib.request.urlopen(url, timeout=30).read()
        # l'adresse contient l'identifiant de l'agenda : /calendar/ical/<identifiant>/private-…
        moi = urllib.parse.unquote(url.split("/ical/")[1].split("/")[0]).lower() if "/ical/" in url else ""
        auj = dt.date.today()
        lignes = list(creneaux(ics, auj, auj + dt.timedelta(days=35), moi))
    except Exception as err:  # jamais le détail : il pourrait contenir l'adresse secrète
        sys.exit(f"Lecture de l'agenda impossible ({type(err).__name__}).")
    print("\n".join(lignes))

if __name__ == "__main__":
    main()
