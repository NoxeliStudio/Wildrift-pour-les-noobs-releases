"""Ajoute à new_champions.json les champions présents dans wrchina.jsonl ou rpn.jsonl mais absents de
builds.json → slugs (nouveau champion). Crée une build de départ par lane (cœur le plus joué, objets du
top joueurs, runes, bottes et sorts RiftPatchNotes) ; merge_meta.py l'affine ensuite à chaque passage.
Usage : python3 -I new_champ.py   (avant merge_meta.py). Une ligne peut porter "slug" si le slug
du site a des tirets (ex. {"k": "xinzhao", "slug": "xin-zhao", ...}) ; sinon slug = clé."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runes import page, SLOT, PATH_FR

d = json.load(open(os.path.join(HERE, '..', 'builds.json')))
NEWP = os.path.join(HERE, 'new_champions.json')
NEW = json.load(open(NEWP)) if os.path.exists(NEWP) else {}
extra = json.load(open(os.path.join(HERE, 'extra_items.json')))
VALS = dict(d.get('vals', {}), **extra.get('vals', {}))
KNOWN = set(VALS) | set(d.get('fr', {})) | set(extra.get('fr', {}))
BOOTS = {"Gluttonous Greaves", "Plated Steelcaps", "Mercury's Treads", "Berserker's Greaves", "Ionian Boots of Lucidity",
         "Boots of Mana", "Boots of Dynamism", "Boots of Swiftness", "Immortal Treads"}
LANES = {'mid': 'mid', 'top': 'baron', 'baron': 'baron', 'solo': 'baron', 'jungle': 'jungle',
         'adc': 'dragon', 'dragon': 'dragon', 'bot': 'dragon', 'duo': 'dragon', 'support': 'support'}


def lane_of(label):
    t = str(label).lower()
    return next((v for k, v in LANES.items() if k in t), None)


def last(path):
    out = {}
    for l in open(os.path.join(HERE, path), encoding='utf-8'):
        if l.strip():
            o = json.loads(l)
            out[o['k']] = o
    return out


def cls(items):
    s = ' '.join(VALS.get(i, {}).get('stats', '') for i in items).lower()
    ap, ad = s.count('puissance'), s.count("dégâts d'attaque")
    return 'ap' if ap > ad else 'ad' if ad else 'tank'


WRC, RPN = last('wrchina.jsonl'), last('rpn.jsonl')
added = []
for k in sorted(set(WRC) | set(RPN)):
    if k in d['slugs'] or k in NEW:
        continue
    w, r = WRC.get(k, {}), RPN.get(k, {})
    rl = {lane_of(b.get('lane')): b for b in r.get('builds') or []}
    top = [i for i, p in sorted((w.get('top') or {}).get('items', []), key=lambda x: -x[1])
           if i in KNOWN and i not in BOOTS]
    lanes = {}
    for label, L in (w.get('lanes') or {}).items():
        ln = lane_of(label)
        cores = sorted((c for c in L.get('cores', []) if all(i in KNOWN for i in c[0])), key=lambda c: -c[2])
        if not ln or not cores:
            continue
        core = list(cores[0][0])
        items = core + [i for i in top + [x for c in cores[1:] for x in c[0]] if i not in core]
        items = list(dict.fromkeys(items))
        runes = sorted(L.get('runes', []), key=lambda c: -c[2])
        rp = rl.get(ln, {})
        pg = page(runes[0][0] if runes else rp.get('runes', []))[0]
        c = cls(core)
        spells = rp.get('spells') or (['Flash', 'Smite'] if ln == 'jungle' else ['Flash', 'Ignite'])
        lanes[ln] = {'start': ['Amplifying Tome' if c == 'ap' else 'Long Sword' if c == 'ad' else 'Ruby Crystal'],
                     'items': items[:5], 'situational': items[5:9],
                     'boots': rp.get('boots') or ('Boots of Mana' if c == 'ap' else "Berserker's Greaves" if ln == 'dragon' else 'Plated Steelcaps'),
                     'runes': pg, 'spells': spells, 'keys': ['1', '3', '2'] if ln == 'jungle' else ['1', '2', '3'],
                     'rune_path': PATH_FR.get(SLOT.get(pg[1], ('',))[0], '') if len(pg) > 1 else '',
                     'keystone': pg[0] if pg else '', 'patch': d.get('patch', '')}
    if lanes:
        NEW[k] = {'slug': w.get('slug') or r.get('slug') or k, 'lanes': lanes}
        added.append(k)
if added:
    json.dump(NEW, open(NEWP, 'w'), ensure_ascii=False, indent=1)
print('nouveaux champions :', added)
