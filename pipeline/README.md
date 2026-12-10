# Mise à jour des builds (builds.json)

> **Exécution automatique (tâche planifiée)** : WebFetch y refuse toute adresse tapée à la main
> (erreur PROVENANCE_REQUIRED, personne pour approuver). Toujours partir d'un WebSearch
> (ex. « wrchina Wild Rift China builds site:wrchina.gg », mode extended), puis WebFetch de la page
> trouvée en demandant de recopier les liens, puis WebFetch de ces liens. Journal : pipeline/last_run.md.

Deux sources, toutes deux du serveur chinois de Wild Rift :
- **wrchina.gg** (source principale) : pour chaque lane, les 3 cœurs d'objets et 2 pages de runes
  les plus joués en Diamant+ (winrate + part des parties), et les objets / runes des vraies builds
  du top ~25 du classement chinois de chaque champion.
- **RiftPatchNotes** : bottes et sorts d'invocateur (et secours si wrchina n'a pas le champion).

Choix de la build (merge_meta.py) : les ordres d'achat d'un même cœur sont fusionnés ; winrate corrigé
de l'échantillon (un set joué dans 15 % des parties garde la moitié de son écart) ; le set le plus joué
n'est remplacé que pour +0,3 point corrigé, et jamais par un set que le top joueurs utilise moins.
Objets 4-5 et bottes améliorées : ceux du top joueurs (≥ 30 %, bottes ≥ 50 %), si leur build
correspond à la lane. Puis les règles de cohérence (un actif, pas d'effets uniques en double…).

Données : RiftPatchNotes, pages `https://riftpatchnotes.com/champion/<slug>`
(builds les plus joués en Diamant+ sur le serveur chinois de Wild Rift).
Les slugs sont dans `builds.json` → `slugs` (clé champion → slug).

## Fichiers
- `base_builds.json` : builds JunglerGG d'origine (objets 4-5, options, touches). Ne pas modifier.
- `rpn.jsonl` : une ligne par champion `{"k", "abilities", "builds", "best"}`.
  Une nouvelle ligne pour un champion remplace l'ancienne ; si elle n'a pas
  d'`abilities`, les anciennes sont gardées.
- `ddnames.txt` : noms officiels français des compétences (Riot Data Dragon).
- `extra_items.json` : noms français et valeurs des objets absents de la base.
- `merge_meta.py` : fusionne tout et écrit `../builds.json`.

## Mise à jour quotidienne
1. Lire la date des stats sur une page (phrase « updated AAAA-MM-JJ »).
   Si elle est identique à `meta_updated` dans `../builds.json` : rien à faire.
2. Sinon, pour chaque slug, extraire les builds avec ce prompt WebFetch :
   `Extract as compact JSON one line, no notes: {"builds": [{"lane", "core": [3 items of the most popular core], "wr", "pr", "boots", "runes": [5 runes], "spells": [2]}], "best": {"core", "wr", "pr"} (highest win-rate core)}. Item/rune names in English. Only lanes explicitly labeled; only the most popular build per lane.`
   Ajouter une ligne `{"k": <clé>, "builds": [...], "best": {...}}` à `rpn.jsonl`.
3. `python3 -I merge_meta.py ../builds.json AAAA-MM-JJ`
4. Si « objets inconnus ignorés » n'est pas vide : ajouter nom français + valeurs
   dans `extra_items.json` (page `https://riftpatchnotes.com/item/<slug>`), relancer l'étape 3.
5. Vérifier (aucun build à 2 objets actifs, aucun objet retiré, runes à 5 éléments), puis commit + push.

## wrchina.gg — chaque jour
Pages : `https://wrchina.gg/c/<slug>/` (même slug que RiftPatchNotes : `builds.json` → `slugs`).
1. Lire la date « stats updated AAAA-MM-JJ » sur `https://wrchina.gg/c/lee-sin/`. Si elle est égale à
   `wrchina_updated` dans `../builds.json` : rien à faire.
2. Sinon, pour chaque slug, WebFetch avec ce prompt (lots de 8 en parallèle) :
   `Extract as compact JSON one line, no notes: {"date": "<stats updated date>", "lanes": {"<lane label exactly as written>": {"cores": [[[3 items], wr, use], ...every core item set listed for this lane, in page order], "runes": [[[runes], wr, use], ...every rune set for this lane]}}, "top": {"n": <number of real builds counted>, "date": "<builds captured date>", "items": [[item, pct], ...], "runes": [[rune, pct], ...]}}. Names exactly as written. Numbers as numbers. Do not invent anything.`
   Ajouter `{"k": <clé champion>, ...réponse}` comme nouvelle ligne de `wrchina.jsonl`
   (la dernière ligne d'un champion gagne). Page en erreur : garder l'ancienne ligne.
   Beaucoup de pages wrchina ne sont pas rafraîchies (date « stats updated » vieille de plusieurs
   semaines) : merge_meta.py ignore toute page de plus de 10 jours avant la date RiftPatchNotes.
3. `python3 -I merge_meta.py ../builds.json <meta_updated actuel ou nouvelle date RPN>` puis
   `python3 -I check.py`, et mettre `wrchina_updated` (date de l'étape 1) dans `../builds.json` :
   `python3 -I -c "import json;p='../builds.json';d=json.load(open(p));d['wrchina_updated']='AAAA-MM-JJ';json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'))"`
4. Si « objets inconnus ignorés » n'est pas vide : nom anglais différent d'un objet connu → l'ajouter
   à `ITEM_ALIAS` dans merge_meta.py ; objet nouveau → `extra_items.json`. Relancer l'étape 3.

## Guides « Comment bien jouer » (guides.json)
`guides.json` : un guide par champion `{"role", "forces", "faiblesses", "combos", "debut", "fin", "astuces"}`, résumé en
français de la section « How to play » de wrchina.gg ; merge_meta.py le copie dans `../builds.json` → `guides`.
Compétences notées `{P}` (passif), `{1}` `{2}` `{3}`, `{4}` (ultime) : l'appli les remplace par les noms de `abilities`.
Pas de mise à jour automatique (les guides changent peu) ; pour un nouveau champion, WebFetch de sa page wrchina avec ce prompt
et ajout de la réponse à guides.json :
`Using only the "How to play" guide section of this page (and its matchup tips), output compact JSON one line, no notes, written in simple French for beginners (tutoiement): {"role": "<1-2 phrases : style de jeu et rôle>", "forces": [3-4 phrases courtes], "faiblesses": [3-4 phrases courtes], "combos": [2-4 combos, ex. "{2} → {1} → {4} : explication courte"], "debut": "<début de partie, 1-3 phrases>", "fin": "<milieu/fin de partie et combats d'équipe, 1-3 phrases>", "astuces": [3-5 astuces concrètes]}. Refer to abilities ONLY with the tokens {P} (passive), {1} (Q), {2} (W), {3} (E), {4} (R / ultimate), never by ability name. Item and rune names in English. Do not invent anything the page does not support.`
Écrire « attaque de base » (jamais « auto » ni « AA ») et « charges » (pas « stacks »).

## Nouveaux champions — automatique
Si la liste des liens wrchina.gg (ou RiftPatchNotes /champions) contient un slug absent de `../builds.json` → `slugs` :
1. WebFetch de sa page wrchina (prompt habituel) et de sa page RiftPatchNotes (prompt habituel + `"abilities": {"passive": [nom, description], "1": [...], "2": [...], "3": [...], "4": [...]}`).
   Ajouter les lignes à `wrchina.jsonl` et `rpn.jsonl` (compétences traduites en français, courtes) ; si le slug a des tirets,
   ajouter `"slug": "<slug>"` à la ligne (la clé `k` reste le slug sans tiret).
2. Ajouter à `ddnames.txt` la ligne `<clé>|<passif>|<1>|<2>|<3>|<4>` (noms officiels français) si on les connaît.
3. Ajouter son guide à `guides.json` (section ci-dessus).
4. `python3 -I new_champ.py` : crée sa build de départ dans `new_champions.json` (cœur le plus joué, objets du top joueurs,
   runes, bottes, sorts). Puis merge_meta.py, check.py et counters.py comme d'habitude (le champion entre aussi dans les matchups).
5. Si son identifiant Data Dragon n'est pas « Clé avec majuscule » (ex. RekSai, MonkeyKing), l'ajouter à `DD_FIX` dans merge_meta.py.

## Matchups (counters) — chaque jour aussi
Source : `https://seemeta.com/en/wild-rift/champions` (serveur chinois, Diamant+,
winrate du champion contre chaque adversaire de sa lane + winrate « attendu »
d'après la force des deux champions ; 5 plus durs et 5 plus faciles par lane).
1. Lire la date des stats (« Stats for <date> »). Si elle est égale à
   `counters_updated` dans `../builds.json` : rien à faire.
2. La page fait ~340 000 caractères : 4 appels WebFetch, offsets 0, 100000, 200000, 300000,
   avec ce prompt, et écrire chaque réponse telle quelle dans `seemeta/1.json` … `seemeta/4.json` :
   `Output ONLY compact JSON, one line, no notes, covering EVERY champion whose matchups appear in this content: {"<Champion>": {"<Lane>": {"h": [["<opponent>", <wr>, <expected>], ...hardest in order], "e": [[...easiest in order]]}}}. Lane names exactly as written (Baron, Jungle, Mid, Dragon, Support). Skip lanes without matchups. Copy numbers exactly; do not invent anything.`
3. `python3 -I counters.py AAAA-MM-JJ` : vérifie les valeurs et le contrôle croisé
   (A contre B + B contre A ≈ 100 %). S'il échoue : refaire l'extraction du morceau en cause.
4. Commit + push de `builds.json`, `pipeline/counters.json` et `pipeline/seemeta/`.
