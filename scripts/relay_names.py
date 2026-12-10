"""Pull the four runners out of the free-text relay fields of the results export."""
import re

STOP = {'pr', 'sb', 'split', 'splits', 'full', 'mile', 'lap', 'laps', 'leg', 'legs', 'anchor', 'lead', 'off', 'dq', 'dnf',
        'relay', 'team', 'heat', 'final', 'finals', 'prelim', 'prelims', 'and', 'the', 'for', 'went', 'out', 'in', 'on',
        'with', 'fr', 'so', 'jr', 'sr', 'i', 'h', 'ih', 'pb', 'lifetime', 'season', 'school', 'record', 'meet', 'new',
        'st', 'nd', 'rd', 'th', 'place', 'won', 'first', 'second', 'third', 'fourth', 'hand', 'time', 'times', 'est',
        'approx', 'na', 'n', 'a', 'unknown', 'alt', 'alternate'}
NAME_OK = re.compile(r"^[A-Z][A-Za-z'’]*(?:\.\s?[A-Z][A-Za-z'’]+|(?:\s[A-Z][A-Za-z'’\-]+){1,2})?(?:-[A-Z][a-z'’]+)?\.?$")


def _clean(piece):
    p = piece.strip(" \t,;:/|-–—.()[]*\"'")
    p = re.sub(r"\s+", " ", p)
    p = re.sub(r"^([A-Z][a-z]?)\s+(?=[A-Z][a-z])", r"\1. ", p) if re.match(r"^[A-Z][a-z]?\s+[A-Z][a-z]{2,}$", p) else p   # 'J Castagno' -> 'J. Castagno'
    p = re.sub(r"^([A-Za-z]{3,})\.(?=[A-Z])", r"\1 ", p)                                                                  # 'Tia.Cooper' -> 'Tia Cooper'
    p = re.sub(r"^([A-Za-z]{1,2})\.\s*", lambda m: m.group(1)[0].upper() + m.group(1)[1:].lower() + ". ", p)            # 'KA.Woods' -> 'Ka. Woods'
    return p.strip()


def parse_runners(text):
    """Return up to four runner names in leg order, or [] when the text holds no recognisable names."""
    if not text:
        return []
    s = str(text).replace('_x000B_', '\n').replace('’', "'")
    # one runner per line written "Last, First": turn each into "First Last"
    lines = [l.strip() for l in s.split('\n') if l.strip()]
    lf = r"([A-Z][A-Za-z'\-]+(?: [A-Z][A-Za-z'\-]+)?),\s*([A-Z][A-Za-z'\-]+)\.?(?:\s+.*)?"
    if len(lines) >= 2 and sum(bool(re.fullmatch(lf, l)) for l in lines) >= max(2, len(lines) - 1):
        lines = [re.sub(r"^" + lf + r"$", lambda m: m.group(2) + ' ' + m.group(1) + (' ' + l[m.end(2):].strip(' .') if l[m.end(2):].strip(' .') else ''), l)
                 if re.fullmatch(lf, l) else l for l in lines]
    s = '\n'.join(lines).replace('\n', ' | ')
    # parentheses: keep a name written inside them, drop splits/notes
    s = re.sub(r"\(([^()]*)\)", lambda m: ' | ' + m.group(1) + ' | ' if re.fullmatch(r"\s*[A-Za-z][A-Za-z.' \-]*\s*", m.group(1)) else ' | ', s)
    s = re.sub(r"\(.*$", ' | ', s)                                  # unclosed '(...'
    s = re.sub(r"\d[\d:.]*(?:\s*[-–]\s*\d[\d:.]*)*h?i?", ' | ', s)  # splits, times, lap lists
    s = re.sub(r"\b(?:fr|so|jr|sr)\b\.?", ' ', s, flags=re.I)
    parts = [p for p in re.split(r"\||,|;|/|\s{2,}|\s[-–—]\s|\s[-–—]|[-–—]\s", s) if p.strip()]
    names = []
    for p in parts:
        p = _clean(p)
        if not p:
            continue
        if '-' in p and p.count('-') >= 2:                      # 'Kingery-James-Foremny-Nabinett'
            names += [_clean(x) for x in p.split('-') if _clean(x)]
            continue
        names.append(p)
    if len(names) < 4:                                          # 'Brown Boehmer Ward Strojny' with single spaces
        out = []
        for n in names:
            words = n.split(' ')
            if len(words) >= 3 and all(w[:1].isupper() for w in words) and not re.match(r"^[A-Z][a-z]?\.", n):
                out += words
            else:
                out.append(n)
        names = out
    if len(names) < 4 and any('-' in n for n in names):         # 'Felton-Wiliams' style pairs
        out = []
        for n in names:
            out += [x for x in n.split('-')] if '-' in n and len(names) + n.count('-') <= 4 else [n]
        names = [_clean(x) for x in out if _clean(x)]
    names = [n for n in names if n.lower().strip('.') not in STOP]
    names = [' '.join(w[:1].upper() + w[1:] if w[:1].islower() else w for w in n.split(' ')) for n in names]
    names = [re.sub(r"^([A-Za-z]{1,2})\.\s*(\w)", lambda m: m.group(1)[0].upper() + m.group(1)[1:].lower() + ". " + m.group(2).upper(), n) for n in names]
    names = [n for n in names if NAME_OK.match(n) and len(n.replace('.', '').replace(' ', '')) >= 2]
    return names[:4] if len(names) >= 3 else []
