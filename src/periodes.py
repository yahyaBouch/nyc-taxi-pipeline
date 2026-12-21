from datetime import date

MOIS = [f"2025-{m:02d}" for m in range(1, 13)]


def bornes(mois):
    annee, num = map(int, mois.split("-"))
    debut = date(annee, num, 1)
    fin = date(annee + (num == 12), num % 12 + 1, 1)
    return debut.isoformat(), fin.isoformat()