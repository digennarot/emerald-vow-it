# Genera il modulo Foundry "Il Voto di Smeraldo" (Nimble, V14) come JSON dell'Adventure.
# usage: python build.py <cartella_modulo> <cartella_immagini_estratte> <cartella_icone_foundry>
# Poi: node pack.cjs <cartella_modulo>  -> scrive packs/avventura (LevelDB)
import hashlib, json, shutil, sys
from pathlib import Path

MOD = "emerald-vow-it"
OUT, IMG, ICONS = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
A = f"modules/{MOD}/assets"

def did(key):  # id Foundry stabile (16 caratteri alfanumerici)
    abc = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    n = int(hashlib.sha1(key.encode()).hexdigest(), 16)
    return "".join(abc[(n >> (6 * i)) % 62] for i in range(16))

used_icons = set()
def icon(p):
    if p.startswith("icons/"): used_icons.add(p)  # le immagini del modulo (token/) le copia build.py
    return p

# ---------------------------------------------------------------- oggetti
def activation(effects=(), dur="none", attack="", dist=1):
    return {"acquireTargetsFromTemplate": False,
            "cost": {"details": "", "quantity": 1, "type": "none", "isReaction": False},
            "duration": {"details": "", "quantity": 1, "type": dur},
            "effects": list(effects), "showDescription": True,
            "targets": {"count": 1, "restrictions": "", "attackType": attack, "distance": dist},
            "template": {"length": 1, "radius": 1, "shape": "", "width": 1}}

def damage(key, formula, dtype):
    eid, oid = did(key + "dmg"), did(key + "out")
    return {"id": eid, "type": "damage", "damageType": dtype, "formula": formula,
            "parentContext": None, "parentNode": None, "canCrit": True, "canMiss": True,
            "on": {"hit": [{"id": oid, "type": "damageOutcome", "outcome": "fullDamage",
                            "parentContext": "hit", "parentNode": eid}]}}

def feature(owner, name, html, img, subtype="feature", dmg=None, attack="", dist=1):
    key = owner + name
    eff = [damage(key, *dmg)] if dmg else []
    return {"_id": did(key), "name": name, "type": "monsterFeature", "img": icon(img),
            "system": {"macro": "", "identifier": "", "rules": [],
                       "activation": activation(eff, "action" if subtype == "action" else "none", attack, dist),
                       "description": html, "subtype": subtype},
            "effects": [], "folder": None, "sort": 0, "flags": {}}

def obj(name, html, img, otype="misc", price=0, folder=None):
    return {"_id": did("item" + name), "name": name, "type": "object", "img": icon(img), "folder": folder,
            "system": {"macro": "", "identifier": "", "rules": [], "activation": activation(),
                       "description": {"public": html, "unidentified": "", "secret": ""},
                       "identified": True, "objectType": otype, "quantity": 1,
                       "unidentifiedName": "Oggetto non identificato", "objectSizeType": "smallSized",
                       "slotsRequired": 1, "stackSize": 1,
                       "properties": {"range": {"min": 2, "max": None}, "reach": {"min": 1, "max": None},
                                      "selected": [], "strengthRequirement": {"value": None, "overridesTwoHanded": False},
                                      "thrownRange": 4},
                       "price": {"value": price, "denomination": "gp"}},
            "effects": [], "sort": 0, "flags": {}}

# ---------------------------------------------------------------- attori
SAVES = {k: {"defaultRollMode": 0, "mod": 0} for k in ("strength", "dexterity", "intelligence", "will")}

def actor(name, atype, level, hp, size, armor, ctype, items, img, desc="", fly=0, walk=6, folder=None):
    system = {"attributes": {"armor": armor, "damageResistances": [], "damageVulnerabilities": [],
                             "damageImmunities": [], "sizeCategory": size,
                             "movement": {"burrow": 0, "climb": 0, "fly": fly, "swim": 0, "walk": walk}},
              "description": desc, "details": {"creatureType": ctype, "level": level},
              "savingThrows": SAVES}
    if atype != "minion":
        system["attributes"]["hp"] = {"max": hp, "temp": 0, "value": hp}
    if atype == "npc":
        system["details"]["isFlunky"] = False
    w = {"tiny": 0.5, "small": 0.5, "medium": 1, "large": 2}[size]
    return {"_id": did("actor" + name), "name": name, "type": atype, "img": icon(img), "folder": folder,
            "system": system, "items": items, "effects": [], "flags": {}, "sort": 0,
            "prototypeToken": {"name": name, "displayName": 20, "actorLink": False, "width": w, "height": w,
                               "texture": {"src": img}, "disposition": -1, "displayBars": 20,
                               "bar1": {"attribute": "attributes.hp"}}}

def uuid(kind, name, label=None):
    pre = {"Actor": "actor", "Item": "item", "RollTable": "table"}[kind]
    return f"@UUID[{kind}.{did(pre + name)}]{{{label or name}}}"

# ---------------------------------------------------------------- cartelle
F = {k: did("folder" + k) for k in ("Actor", "Item", "JournalEntry", "Scene", "RollTable", "Playlist")}
FOLDER_NAME = "Il Voto di Smeraldo"
folders = [{"_id": F[t], "name": FOLDER_NAME, "type": t, "color": "#1f6b4f", "sorting": "a",
            "folder": None, "sort": 0, "flags": {}} for t in F]

# ---------------------------------------------------------------- mostri
IN = "Zia Fatata"; UN = "Zio Fatato"
RUNIC = ("Protezione Runica.", "<p>Ha armatura <strong>Pesante</strong> finché gli sposi non vengono liberati. "
         "Quando Merrin e Drayna sono liberi, togli l'armatura dalla scheda (Armatura: nessuna).</p>",
         "icons/equipment/neck/amulet-carved-runed-othila-fehu-grey.webp")
DUO = ("Duo Leggendario.", "<p>Dopo il turno di ogni eroe agisce <strong>uno dei due</strong> (a scelta del GM): "
       "o la Zia o lo Zio, non entrambi.</p>", "icons/svg/combat.svg")
IN_DESC = ("<p>I parenti fatati della sposa, sacerdoti della Sposa di Smeraldo. Combattono insieme come "
           "<strong>Duo Leggendario</strong> nella Cappella di Hopkirk.</p>"
           "<p><strong>Adattare al gruppo:</strong> 100 PF sono pensati per 4 eroi. Usa <strong>25 PF per eroe</strong> "
           "ciascuno (3 eroi: 75; 5 eroi: 125; 6 eroi: 150).</p>"
           "<p><em>Livello indicativo (6): il pieghevole non lo riporta.</em></p>")
in_laws = [
    actor(IN, "soloMonster", "6", 100, "medium", "heavy", "Fata (Suoceri)", [
        feature(IN, *RUNIC), feature(IN, *DUO),
        feature(IN, "Smettetela di picchiarvi!", "<p><strong>Reazione, 1/round.</strong> Scambia la posizione di "
                "due creature entro Portata 4.</p>", "icons/magic/movement/trail-streak-zigzag-yellow.webp"),
        feature(IN, "Magia Birichina.", "<p>Movimento 8, poi (Gittata 6) <strong>1d4+10</strong> danni psichici "
                "(ignora l'armatura).</p>", "icons/magic/control/hypnosis-mesmerism-swirl.webp",
                "action", ("1d4+10", "psychic"), "range", 6),
    ], f"{A}/token/zia-fatata.svg", IN_DESC, folder=F["Actor"]),
    actor(UN, "soloMonster", "6", 100, "medium", "heavy", "Fata (Suoceri)", [
        feature(UN, *RUNIC), feature(UN, *DUO),
        feature(UN, "Randellata.", "<p>Movimento 6, poi attacca: <strong>1d4+20</strong> danni. "
                "Se colpisce: <strong>Afferrato</strong> (fuga CD 12).</p>",
                "icons/skills/melee/unarmed-punch-fist.webp", "action", ("1d4+20", "bludgeoning")),
    ], f"{A}/token/zio-fatato.svg", IN_DESC, folder=F["Actor"]),
]
EVASION = ("Elusività Fatata.", "<p>Gli attacchi contro le Fate si tirano con <strong>svantaggio</strong> e "
           "mancano con un risultato di <strong>2 o meno</strong>.</p>", "icons/magic/air/wind-swirl-pink-purple.webp")
faeries = [
    actor("Fata", "npc", "2", 20, "tiny", "none", "Fata", [
        feature("Fata", *EVASION),
        feature("Fata", "Magia Birichina.", "<p>(Gittata 6) <strong>1d4+10</strong> danni psichici (ignora "
                "l'armatura).</p>", "icons/magic/control/hypnosis-mesmerism-swirl.webp",
                "action", ("1d4+10", "psychic"), "range", 6),
    ], f"{A}/token/fata.svg", fly=6, walk=2, folder=F["Actor"]),
    actor("Fata Burlona", "npc", "4", 38, "tiny", "none", "Fata", [
        feature("Fata Burlona", *EVASION),
        feature("Fata Burlona", "Bomba Scherzosa.", "<p>(Gittata 4) <strong>2d4+10</strong>. Se colpisce, "
                "scegli 1 effetto per 1 round:</p><ul><li><strong>Gomma Appiccicosa:</strong> Rallentato.</li>"
                "<li><strong>Gas Puzzolente:</strong> Avvelenato.</li></ul>", "icons/magic/air/fog-gas-smoke-green.webp",
                "action", ("2d4+10", "bludgeoning"), "range", 4),
    ], f"{A}/token/fata-burlona.svg", fly=6, walk=2, folder=F["Actor"]),
    actor("Torta Stregata", "npc", "6", 90, "medium", "none", "Costrutto (dolce)", [
        feature("Torta Stregata", "Dolce Richiamo.", "<p>(Gittata 8) Tiro salvezza di <strong>VOL CD 14</strong>. "
                "Se fallisce, il bersaglio si muove verso di te.</p>",
                "icons/magic/control/hypnosis-mesmerism-eye.webp", "action", None, "range", 8),
        feature("Torta Stregata", "Battaglia di Cibo!", "<p><strong>2d8</strong> danni a tutti i nemici adiacenti. "
                "Se subiscono danni, sono <strong>Stregati</strong>: spendi subito una delle loro azioni, "
                "poi l'effetto termina.</p>", "icons/consumables/grains/muffin.webp",
                "action", ("2d8", "bludgeoning")),
    ], f"{A}/token/torta-stregata.svg",
        "<p>PF: <strong>50 +10 per eroe</strong>. La scheda è impostata a 90 (4 eroi): adattala al gruppo.</p>"
        "<p><em>Livello indicativo (6): il pieghevole non lo riporta.</em></p>", folder=F["Actor"]),
    actor("Utensile Stregato", "minion", "1/2", 0, "tiny", "none", "Oggetto animato", [
        feature("Utensile Stregato", "Infilzata.", "<p><strong>1d6</strong> danni.</p>",
                "icons/tools/cooking/fork-steel-grey.webp", "action", ("1d6", "piercing")),
    ], f"{A}/token/utensile-stregato.svg",
        "<p>3 per eroe, in cucina. Il pieghevole li indica solo come «gregari d6».</p>"
        "<p><em>Livello indicativo (1/2).</em></p>", folder=F["Actor"]),
]
actors = in_laws + faeries

# ---------------------------------------------------------------- pregenerati (4 esportati dal mondo + 10 da dati Nimble, livello 6)
PREGEN_FOLDER = did("folderPregen")
folders.append({"_id": PREGEN_FOLDER, "name": "Personaggi pregenerati", "type": "Actor", "color": "#2e5c8a",
                "sorting": "a", "folder": F["Actor"], "sort": 0, "flags": {}})
pregens = json.loads((Path(__file__).parent / "pregenerati.json").read_text(encoding="utf-8"))
for p in pregens:
    p.update(folder=PREGEN_FOLDER, ownership={"default": 0}, sort=0)
    tok = f"{A}/token/{p['name'].lower().replace(' ', '-')}.svg"  # build/token/, fatto con build/mktoken.py
    assert (Path(__file__).parent / "token" / tok.rsplit("/", 1)[1]).exists(), tok
    p["img"] = p["prototypeToken"]["texture"]["src"] = tok
    for it in p["items"]:
        if it["img"].startswith("icons/"): icon(it["img"])  # le icone systems/nimble/... le controlla il sistema
actors = actors + pregens

# ---------------------------------------------------------------- PNG (schede semplici: il pieghevole non dà statistiche)
NPC_FOLDER = did("folderPNG")
folders.append({"_id": NPC_FOLDER, "name": "Personaggi non giocanti", "type": "Actor", "color": "#7a7f87",
                "sorting": "a", "folder": F["Actor"], "sort": 0, "flags": {}})
NPCS = [  # nome, ritratto, tipo, livello, PF, disposizione (1 amico, 0 neutrale), descrizione
    ("Merrin", "png-merrin", "Umanoide", "1", 10, 1, "Lo sposo. Congelato nella Cappella; una volta libero si ribella ai Suoceri."),
    ("Drayna", "png-drayna", "Umanoide (mezza fata)", "1", 10, 1,
     "La sposa, mezza fata (pelle ambrata, occhi castani). Congelata nella Cappella; una volta libera si ribella ai Suoceri."),
    ("Lyra", "png-lyra", "Umanoide", "1", 12, 1, "Oste del Gatto Errante, anima della resistenza."),
    ("Tafeo", "png-tafeo", "Umanoide", "1", 10, 1, "Bardo al Gatto Errante: canta una canzone che non sa di conoscere."),
    ("La madre dello sposo", "png-madre-dello-sposo", "Umanoide", "1", 10, 0,
     "Madre di Merrin, in Cantina. Convinta (a torto) che Drayna abbia stregato il figlio."),
    ("Tarwin", "png-tarwin", "Umanoide", "3", 28, 1,
     "Ranger, salvato all'Arena; guida gli eroi attraverso il Labirinto di Rovi. Cerca la sorellastra Arla."),
    ("Arla", "png-arla", "Umanoide", "1", 10, 1,
     "Apprendista fornaia, rinchiusa nella dispensa della Cucina. Sorellastra di Tarwin, figlia di Pampo."),
    ("Pampo", "png-pampo", "Umanoide", "2", 18, 1,
     "Fabbro, padre di Arla; ha forgiato le sbarre e gli anelli runici. Rinchiuso nella Stanza degli Ospiti."),
    ("Sandals", "png-sandals", "Umanoide", "1", 10, 1, "Calzolaio ambulante, incontrato in viaggio. Lascia le scarpe nella buca delle lettere del ponte levatoio e riceve in cambio monete fatate."),
]
TARWIN_BOW = feature("Tarwin", "Arco Lungo.", "<p>(Gittata 12) <strong>1d8+3</strong> danni perforanti. "
                     "<em>Statistica indicativa, non nel pieghevole.</em></p>", "icons/weapons/bows/longbow-recurve.webp",
                     "action", ("1d8+3", "piercing"), "range", 12)
npcs = []
for name, por, ctype, level, hp, disp, desc in NPCS:
    a = actor(name, "npc", level, hp, "medium", "none", ctype, [TARWIN_BOW] if name == "Tarwin" else [],
              f"{A}/token/{por}.svg", f"<p>{desc}</p><p><em>Scheda semplice: livello e PF indicativi.</em></p>",
              folder=NPC_FOLDER)
    a["prototypeToken"]["disposition"] = disp
    npcs.append(a)
actors = actors + npcs

# ---------------------------------------------------------------- oggetti
I = F["Item"]
items = [
    obj("Invito di Nozze", "<p><em>Carissimi amici e vicini di Hopkirk, siete cordialmente invitati all'unione di "
        "Merrin e Drayna!</em></p><p>Offerto alla buca delle lettere smeraldo del ponte levatoio, lo fa abbassare.</p>",
        "icons/sundries/documents/envelope-sealed-red-brown.webp", folder=I),
    obj("Rosa della Danzatrice", "<p>Mentre sei <strong>Morente</strong>, puoi fare un tiro salvezza di "
        "<strong>DES</strong> (invece che di FOR) per agire senza subire una Ferita. Ogni uso cade un petalo. "
        "Parte con [[/r 1d10]] petali.</p>", "icons/commodities/flowers/bouquet-pink.webp", folder=I),
    obj("Boccale del Campione", "<p><strong>1/riposo sicuro.</strong> Bevi dal boccale e fai un tiro salvezza di "
        "<strong>FOR</strong> con svantaggio: ottieni PF temporanei pari al risultato.</p>",
        "icons/consumables/drinks/alcohol-beer-stein-wooden-metal-brown.webp", folder=I),
    obj("Bouquet Ammaliante", "<p>Quando viene lanciato si sfalda, ma <strong>stordisce</strong> un bersaglio, "
        "travolto da un affetto senza meta.</p>", "icons/commodities/flowers/cornflower-blue.webp", "consumable", folder=I),
    obj("Lancia Verde", "<p><strong>1/riposo sicuro</strong>, puoi brandire questa minuscola arma: i piccoli animali "
        "nei dintorni accorrono, cavallereschi, in aiuto di chi la impugna. Ogni turno compiono l'azione "
        "<strong>Aiutare</strong>, finché il portatore non fallisce un tiro; allora se la danno a gambe.</p>",
        "icons/weapons/polearms/spear-flared-bronze-teal.webp", folder=I),
    obj("Tacco di Smeraldo", "<p>Fracassalo per liberare l'essenza residua della Sposa: per un breve periodo "
        "tutti i presenti sono spinti a ballare, cantare e festeggiare.</p>",
        "icons/commodities/gems/gem-faceted-diamond-green.webp", "consumable", folder=I),
    obj("Campanelli Bizzarri", "<p>Scuotili e qualsiasi strumento vicino suona da solo, alla perfezione.</p>",
        "icons/tools/instruments/chimes-wood-white.webp", folder=I),
    obj("Amuleto degli Anelli Runici", "<p>Forgiato da Pampo fondendo gli anelli nuziali runici, nella forma "
        "preferita da chi lo riceve. Mentre lo indossi, <strong>1/giorno</strong> eviti una magia che "
        "influenzerebbe la tua mente, e ne conosci la fonte.</p>",
        "icons/equipment/neck/amulet-carved-runed-othila-fehu-grey.webp", folder=I),
    obj("Biscotti di Arla", "<p>Uno per eroe. Mangiarne uno equivale a spendere un <strong>Dado Vita</strong>.</p>",
        "icons/consumables/grains/muffin.webp", "consumable", folder=I),
    obj("Gioielli tra i Detriti", "<p>Trovati nel Borgo Vuoto con una prova di Percezione CD 12. "
        "Valore: 50 mo.</p>", "icons/commodities/treasure/brooch-jewel-gold-blue.webp", price=50, folder=I),
]

# ---------------------------------------------------------------- tabelle
def table(name, formula, rows, img, desc=""):
    tid = did("table" + name)
    return {"_id": tid, "name": name, "img": icon(img), "description": desc, "formula": formula,
            "replacement": True, "displayRoll": True, "folder": F["RollTable"], "sort": 0, "flags": {},
            "results": [{"_id": did(tid + str(i)), "type": "text", "name": r, "description": r,
                         "img": "icons/svg/d20-black.svg", "weight": 1, "range": [i, i], "drawn": False, "flags": {}}
                        for i, r in enumerate(rows, 1)]}

tables = [
    table("Via Vecchia: i compiti dello staff", "1d6", [
        "Mi fai le trecce, vero? (Una criniera di serpenti.)",
        "Non mi rivolge la parola! (Lei è immaginaria.)",
        "Suonami qualcosa! (Un liuto senza corde.)",
        "Dai da mangiare al mio cucciolo! (Un Wocklet schizzinoso, un cucciolo di jabberwock.)",
        "Questo Bogey mi ha rubato il posto! (Un mostro peloso alto 2 metri e mezzo, rannicchiato su una sedia troppo piccola.)",
        "Versami una tazza di tè! (La teiera è comicamente enorme e incredibilmente pesante.)",
    ], "icons/consumables/drinks/alcohol-beer-mug-yellow.webp",
        "<p>Ogni eroe tira 1d6 quando gli ospiti fatati della Via Vecchia lo scambiano per un cameriere.</p>"),
    table("Voci al Gatto Errante", "1d4", [
        "«È stata la sposa a portarci questa piaga. Qualcuno deve trovarla...»",
        "«Merrin sapeva che lei era mezza fata: ci ha maledetti tutti!»",
        "«I suoi suoceri ci tengono in ostaggio: come possiamo cacciarli?»",
        "«Continua a sorridere, o ti getteranno nella loro arena!»",
    ], "icons/skills/social/diplomacy-writing-letter.webp"),
]

# ---------------------------------------------------------------- diario
def page(name, html, sort):
    return {"_id": did("page" + name), "name": name, "type": "text", "sort": sort,
            "title": {"show": True, "level": 1}, "text": {"format": 1, "content": html},
            "ownership": {"default": -1}, "flags": {}}

def box(title, body):  # riquadro testo da leggere/info per il GM
    return f'<blockquote><p><strong>{title}</strong></p>{body}</blockquote>'

def dc(skill, en, n):
    return f"prova di <strong>{skill}</strong> ({en}) CD {n}"

ACT = lambda n, l=None: uuid("Actor", n, l)
SCN = lambda key, label: f"@UUID[Scene.{did('scene-' + key)}]{{{label}}}"
IT = lambda n, l=None: uuid("Item", n, l)

P = []
HANDOUTS = [("invito-illustrato", "Invito illustrato", f"{A}/handout/invito-di-nozze.webp", "L'invito alle nozze di Merrin e Drayna", 150000, -1),
            ("cartello", "La buca delle lettere", f"{A}/handout/cartello-ponte-levatoio.webp", "Sopra il ponte levatoio del Maniero", 300000, 0),
            ("mappa-giocatori", "Mappa di Hopkirk", f"{A}/hopkirk-map.png", "Il villaggio di Hopkirk", 400000, 0)]
HO = lambda key, label: f"@UUID[JournalEntry.{did('journal-invite')}.JournalEntryPage.{did('page-' + key)}]{{{label}}}"
P.append(("Introduzione", f"""
<p><img src="{A}/cover.png" style="float:right;max-width:40%;margin-left:1em" /></p>
<p><em>Mandate all'aria il matrimonio perfetto in questa avventura fiabesca, ispirata al mondo delle fate,
per eroi di <strong>livello 6</strong>!</em></p>
{box("L'invito", "<p><em>Carissimi amici e vicini di Hopkirk,<br/>siete cordialmente invitati all'unione di Merrin e Drayna! "
"Venite a condividere canti, banchetti e allegria, perché la festa durerà finché ogni cuore non sarà colmo, ogni voce "
"roca e ogni anima traboccante di felicità.<br/>Che la loro gioia non abbia mai fine!</em></p>")}
<p>Handout per i giocatori nel diario «Invito di Nozze (per i giocatori)»: {HO("invito-illustrato", "l'invito illustrato")},
{HO("cartello", "la buca delle lettere")} del ponte levatoio e {HO("mappa-giocatori", "la mappa di Hopkirk")} senza segnaposto.
Cartello e mappa sono nascosti ai giocatori: mostrali con «Mostra ai giocatori» quando servono.</p>
<h2>Agganci</h2>
<ol>
<li><strong>Una strana ricompensa.</strong> Dopo l'ultima avventura, insieme alla paga, gli eroi hanno ricevuto
un {IT("Invito di Nozze")} mai aperto.</li>
<li><strong>A secco.</strong> Le merci di Hopkirk hanno smesso di arrivare. La locanda preferita degli eroi è a corto
di cibo e bevande: il proprietario chiede di rintracciare le consegne mancate, promettendo di dedicare loro un piatto
al ritorno.</li>
<li><strong>Consegna a caso.</strong> Un corvo sorvola il gruppo e lascia cadere un {IT("Invito di Nozze")} tra le mani
di uno degli eroi.</li>
</ol>
<h2>Cosa sta succedendo?</h2>
<p>L'incantevole villaggio di Hopkirk ha esultato quando i suoi Merrin e Drayna si sono fidanzati. Quando è arrivata la
famiglia fatata di Drayna, gli abitanti hanno accolto volentieri la promessa del «matrimonio perfetto!».</p>
<p>All'inizio è stato delizioso: musica per le strade, tavole traboccanti di cibo, risate giorno e notte. Ma i giorni
sono diventati settimane, e la festa non è mai finita. Il sonno è stato bandito, i campi abbandonati, i bambini vagano
storditi tra dolci e canzoni.</p>
<p>I suoceri si sono impadroniti del matrimonio con voti tutti loro: un rituale per evocare la loro patrona, la
<strong>Sposa di Smeraldo</strong>. Se verrà chiamata, legherà il mondo mortale al suo dominio: una festa senza fine in
cui ogni istante è danza e delizia... finché la gioia non si consuma in frenesia, i corpi crollano per lo sfinimento e
la realtà si sfilaccia sotto un'allegria incessante.</p>
<p>Ora che i due sposi sono scomparsi e gli abitanti appassiscono sotto l'allegria soffocante degli ospiti fatati,
una cosa è chiara: <strong>qualcuno DEVE fermare questo matrimonio.</strong></p>
{box("Nota per il GM: quanto tempo resta?", "<p>Il pieghevole non dice perché il rituale non si sia ancora compiuto. "
"Proposta: la Sposa varca il velo quando l'ultimo abitante crolla sfinito, perché il rito si nutre della loro allegria "
"forzata. La resistenza di Lyra è ciò che la trattiene ancora, e le provviste non stregate bastano per pochi giorni. "
"Se il gruppo perde tempo, mostra la Sposa sempre più nitida nella Cappella e gli abitanti che crollano per strada.</p>")}
<h2>Luoghi dell'avventura</h2>
<p>Borgo Vuoto → Via Verde → Il Gatto Errante (e la Cantina) → Via Vecchia → L'Arena → Il Maniero → Cappella di Hopkirk.
La scena <strong>Hopkirk</strong> ha un segnaposto per ogni luogo collegato alla pagina corrispondente. I tre combattimenti hanno una battle map a parte,
con muri, porte e mostri nascosti: {SCN("arena", "L'Arena")}, {SCN("cucina", "Cucina del Maniero")}
e {SCN("cappella", "Cappella di Hopkirk")}.</p>
<h2>Note per il GM</h2>
<p>I nomi delle prove sono in italiano, con il nome inglese della scheda Nimble tra parentesi. Livelli dei Suoceri,
della Torta e degli Utensili sono indicativi: il pieghevole non li riporta.</p>
<p><em>Testo: Finley Overland, Tyler Overland ed Evan Diaz. Arte: Goce Ilievski, Qatlas, Evan Diaz. Design: Evan Diaz.
© 2025 Nimble Co. Traduzione italiana per uso personale.</em></p>
"""))

P.append(("Incontri di viaggio", f"""
<p>Durante il viaggio verso Hopkirk, scegli o tira uno di questi incontri.</p>
<ul>
<li><strong>Il ponte dell'incanto.</strong> Sulla strada compare un allegro calzolaio di nome Sandals. Si vanta:
«Quelli di Hopkirk comprano le mie scarpe più in fretta di quanto riesca a cucirle!». Sente la musica provenire da
dentro, ma non è mai stato fatto entrare. «A pensarci bene, non esce mai nessuno...». Conosce un po' la pianta del
villaggio. <em>(Nota per il GM: le merci non entrano più, ma le scarpe sì. Sandals le lascia nella buca delle
lettere del ponte levatoio e la mattina dopo ci trova in cambio monete fatate, che ha in tasca: luccicano di verde.)</em></li>
<li><strong>Campi in festa.</strong> Gli uccelli decorano gli spaventapasseri con fiori, gracchiando come per
festeggiare. Se un eroe sa parlare con gli animali: «Felici sposi!», «Sposa di Smeraldo!». Se disturbati, volano
verso il Maniero sulla collina di Hopkirk.</li>
<li><strong>Febbre nuziale.</strong> Due banditi vengono sorpresi a saccheggiare una carrozza abbandonata. Sembrano
troppo innamorati per combattere e consegnano volentieri il bottino mentre uno chiede la mano all'altro.
{dc("Intuizione", "Insight", 16)}: il loro entusiasmo rasenta la disperazione.</li>
</ul>
"""))

P.append(("Borgo Vuoto", f"""
{box("Borgo Vuoto", "<p><em>Fuori dalle palizzate del villaggio, fattorie deserte. Le porte pendono aperte, i carretti ingombrano la strada.</em></p>")}
<ul>
<li>Un ponte levatoio sollevato blocca l'ingresso a Hopkirk. Al di là risuonano musica e acclamazioni.</li>
<li>Il borgo sembra abbandonato. Inviti di nozze sparsi ovunque, infilati sotto le porte.</li>
<li>Gli animali da fattoria girano liberi, raccogliendo decorazioni per i loro recinti e trascinando nastri.
{dc("Percezione", "Perception", 12)}: tra i detriti ci sono dei {IT("Gioielli tra i Detriti", "gioielli (50 mo)")}!</li>
<li><strong>Ponte levatoio.</strong> Sopra c'è una buca delle lettere verde smeraldo con la scritta: «Solo invitati!»,
che apre la sua «bocca» (handout: {HO("cartello", "la buca delle lettere")}). Si abbassa quando le si offre un {IT("Invito di Nozze", "invito")}; gli eroi però possono
anche scalare le mura o trovare qualsiasi altra soluzione creativa!</li>
</ul>
"""))

P.append(("Via Verde", f"""
{box("Via Verde", "<p><em>Alberi della cuccagna e fiori circondano un banchetto all'aperto. La gente balla, ride e banchetta senza sosta.</em></p>")}
<ul>
<li>Diversi invitati (i suoceri fatati: alti, aggraziati) guidano la folla esaltata: «Agli sposi, Drayna e Merrin!».
Ballerini fanatici, camerieri felici con vassoi traboccanti. «Prego, servitevi!»</li>
<li><strong>Sfida di mangiate.</strong> Un invitato rumoroso e rotondo (un suocero fatato) cerca sfidanti: «Chi riesce a
mangiare più di me?». Davanti a lui si ammucchiano torte e carne. Al meglio delle 3: prova di <strong>Forza</strong>
contro il suo tiro (+5; un Nano può ritirare 1 fallimento). Anche gli abitanti partecipano felici, ma perdono.
Successo: riceve in dono un {IT("Boccale del Campione")}. Fallimento: Avvelenato per 1 ora.</li>
<li><strong>Sfida di ballo.</strong> Un'invitata snella (una suocera fatata) invita un eroe: «Chi riesce a ballare
più di me?». Volteggia senza fine. Al meglio delle 3: prova di <strong>DES</strong> contro il suo tiro (+7; uno Zefiro
può ritirare 1 fallimento). Successo: riceve in dono una {IT("Rosa della Danzatrice")}. Fallimento: [[/r 1d10]] danni
volteggiando contro una pila di bicchieri. Anche gli abitanti partecipano, ma perdono.</li>
<li><strong>Che hanno questi ospiti?</strong> Sono TROPPO felici. Sorrisi stanchi, occhi iniettati di sangue, piedi
sporchi di terra e pieni di vesciche: la loro festa febbrile è involontaria. {dc("Intuizione", "Insight", 14)}: non
tutti. Alcuni ospiti sono maledetti, altri recitano. L'oste, <strong>Lyra</strong>, in particolare osserva con attenzione
voi e i suoceri, che non sembrano di Hopkirk: la loro gioia infinita è autentica.</li>
</ul>
{box("Festeggiamenti stregati", "<p>Ogni eroe che balla o assaggia il cibo deve superare un tiro salvezza di <strong>VOL CD 13</strong> "
"o essere sopraffatto da un impulso festoso di mangiare, bere e ballare (dura finché non subisce danni: basta uno schiaffo).</p>")}
{box("Nota per il GM: chi sono questi «suoceri»?", "<p>Gli sfidanti della mangiata e del ballo <strong>non</strong> sono la "
f"{ACT(IN)} e lo {ACT(UN)}, che da settimane officiano il rituale nella Cappella. Sono altri parenti fatati della sposa, "
"zii e cugini della stessa famiglia: sono loro il «resto dei suoceri» cacciato nell'Epilogo.</p>")}
<ul>
<li><strong>Lyra</strong> cerca di catturare lo sguardo degli eroi: «Non inghiottite, non masticate: venite con me».
Li conduce al Gatto Errante e dice: «Sorridete. Arrivo subito...»</li>
</ul>
{box("Aiutateci!", "<p>Se tutto il gruppo viene stregato, Lyra arriva ballando e pesta loro i piedi per spezzare l'incanto.</p>")}
"""))

P.append(("Il Gatto Errante", f"""
{box("Il Gatto Errante", "<p><em>Una taverna incantevole: ghirlande, agrifoglio, un fuoco scoppiettante. La festa della strada entra ed esce dalla porta.</em></p>")}
<ul>
<li>Lyra fa la padrona di casa con maestria: va dietro al bancone e versa da bere a paesani e visitatori. Incoraggia
gli eroi a mescolarsi per un po': un'ottima occasione per raccogliere voci (tabella {uuid("RollTable", "Voci al Gatto Errante")}):
<ul>
<li>«È stata la sposa a portarci questa piaga. Qualcuno deve trovarla...»</li>
<li>«Merrin sapeva che lei era mezza fata: ci ha maledetti tutti!»</li>
<li>«I suoi suoceri ci tengono in ostaggio: come possiamo cacciarli?»</li>
<li>«Continua a sorridere, o ti getteranno nella loro arena!»</li>
</ul></li>
<li>C'è chi gioca a carte, chi chiacchiera in un angolo e un bardo che canta una melodia allegra.</li>
<li>La gente nell'angolo è loquace e allegra e brinda «Agli sposi!». I sorrisi svaniscono non appena pensano che i
suoceri non guardino, e borbottano voci.</li>
<li>Un gruppo gioca a carte. {dc("Esame", "Examination", 12)} (o qualsiasi Imbroglione): quella mano non è valida!
Fanno finta di giocare e si sussurrano voci.</li>
<li>Un bardo, <strong>Tafeo</strong>, canta una melodia allegra dal testo inquietante. Non ne conosce l'origine: forse
l'ha sognata?</li>
</ul>
{box("La canzone di Tafeo", "<p><em>Sangue e spago, cardo e timo,<br/>veste di salvia e chioma di vino,<br/>"
"pallida pelle e verde lo sguardo:<br/>tremiamo alla Sposa di Smeraldo!</em></p>")}
<ul>
<li>{dc("Sapere", "Lore", 16)} (o qualsiasi Tessicanto): è la storia di un'oscura divinità fatata, legata a baldorie
senza fine. Il suo ingresso nel mondo mortale sarebbe disastroso.</li>
<li><strong>Dopo aver socializzato.</strong> Lyra raggiunge gli eroi e li porta giù in cantina, dietro al bancone:
«Venite, in silenzio...»</li>
</ul>
"""))

P.append(("La Cantina", f"""
{box("La Cantina", "<p><em>Un ferro di cavallo appeso, sale sulla soglia.</em> Lyra: «Attenti agli amuleti, li tengono lontani dai ficcanaso».</p>")}
<ul>
<li><strong>Netto contrasto.</strong> Buio, silenzio. Mucchi di scarpe, consumate dai valzer, si accumulano negli angoli.
Avventori sfiniti parlano apertamente, mangiando piccoli bocconi di razioni. A una donna stanno insegnando a ballare,
ma è così stanca da non reggersi in piedi.</li>
<li>Lyra spiega che la famiglia allargata di Drayna sono fate venute dalla <strong>Terra Selvaggia</strong>
(Wildscape), che hanno trasformato il villaggio in una prigione festosa. Chi dissente viene rapito dai suoceri e portato
al Maniero o all'Arena. Sono settimane che non vedono né la sposa né lo sposo.</li>
<li>Lyra implora gli eroi di raggiungere il Maniero, liberare i dissidenti e mettere fine in fretta a quel che sta
succedendo: stanno finendo le provviste non stregate.</li>
<li>Tra la folla c'è la <strong>madre dello sposo</strong>. Giura che il figlio è innocente: «Dev'essere stato stregato
da Drayna» (falso). Implora che venga liberato. Porta con sé un ritratto dei fidanzati.
{dc("Intuizione", "Insight", 10)}: Drayna ha la pelle ambrata e gli occhi castani, non è la Sposa di Smeraldo della
canzone di Tafeo!</li>
<li>Lyra mostra al gruppo un'uscita sul retro che dà sulla Via Vecchia.</li>
</ul>
"""))

P.append(("Via Vecchia", f"""
{box("Via Vecchia", "<p><em>Trasformata in un elegante ricevimento in giardino.</em></p>")}
<ul>
<li>Strani ospiti fatati festeggiano in abiti sgargianti, circondati da fronde e fiori. Minuscoli folletti nuotano in
calici decorati spettegolando su un «torneo», e i Gremlin si scambiano storie di dispetti e caos davanti a tazze di
miele, eccitati per l'imminente «era della baldoria!».</li>
<li>«Ah, è arrivato il personale!» Ogni eroe viene trascinato in un compito: ognuno tira [[/r 1d6]]
(tabella {uuid("RollTable", "Via Vecchia: i compiti dello staff")}).
<ol>
<li><strong>Mi fai le trecce, vero?</strong> (Una criniera di serpenti.)</li>
<li><strong>Non mi rivolge la parola!</strong> (<em>Lei</em> è immaginaria.)</li>
<li><strong>Suonami qualcosa!</strong> (Un liuto senza corde.)</li>
<li><strong>Dai da mangiare al mio cucciolo!</strong> (Un Wocklet schizzinoso, un cucciolo di jabberwock.)</li>
<li><strong>Questo Bogey mi ha rubato il posto!</strong> (Un mostro peloso alto 2,5 m, rannicchiato su una sedia troppo piccola.)</li>
<li><strong>Versami una tazza di tè!</strong> (La teiera è comicamente enorme e incredibilmente pesante.)</li>
</ol></li>
</ul>
{box("Non ci sono soluzioni prestabilite!", "<p>Premia la creatività degli eroi nel portare a termine ogni compito: "
"usa prove di abilità, capacità, o lascia semplicemente che descrivano cosa fanno. Se il successo è clamoroso, "
f"ricompensali con denaro fatato e il {IT('Bouquet Ammaliante')}.</p><p><strong>Prestazione scarsa.</strong> Se se la "
"cavano male, subiscono danni lievi a seconda del caso (da 2d4 a 2d12): potrebbero essere presi di mira dagli scherzi "
"di uno stormo di folletti, venire morsi o subire danni psichici per l'imbarazzo!</p>")}
<ul>
<li>Un vicolo porta all'<strong>Arena</strong>, da cui si sentono acclamazioni.</li>
<li>La strada per il <strong>Maniero</strong> è bloccata da un labirinto di rovi spinosi. Una
{dc("Natura", "Naturecraft", 15)} (o Potenza, Might) permette a un eroe di orientarsi (o di farsi strada a forza) nella
macchia. A ogni tentativo, gli eroi subiscono <strong>20 danni meno il risultato</strong>. Se falliscono, si ritrovano
al punto di partenza.</li>
</ul>
"""))

P.append(("L'Arena", f"""
{box("L'Arena", "<p><em>Uno spettacolo per il divertimento degli spettatori.</em></p>")}
<p>Battle map: {SCN("arena", "L'Arena")} (le Fate sono sulla sabbia; si entra dai cancelli nord e sud. Lo sfondo è la sera.
Per combattere di notte usa {SCN("arena-notte", "L'Arena (notte)")}: stessi muri, mostri e luci, ma più buio.</p>
<ul>
<li>Fate in groppa a maiali fanno giostra contro paesani terrorizzati che corrono in tondo; le lance li mancano di poco,
con grande divertimento del pubblico. Vedendo gli eroi, i paesani gridano aiuto: gli eroi possono prendere il loro posto
e combattere <strong>1 {ACT("Fata")} e 1 {ACT("Fata Burlona")} per eroe</strong>.</li>
<li>Chi ha il punteggio di Intuizione (Insight) più alto capisce che si tratta più di <em>intrattenimento</em> che di
<em>guerra</em>. Gli eroi che si esibiscono in buffonate vengono premiati dalle acclamazioni del pubblico
(<strong>+1d20 danni</strong>, 1/round); quelli noiosi vengono puniti dai fischi (<strong>svantaggio a tutti i
tiri</strong>).</li>
<li>Tra i paesani salvati e riconoscenti c'è <strong>Tarwin</strong>, un ranger del posto. Si lamenta che la sua
sorellastra è stata portata al Maniero di Hopkirk. Se il gruppo promette di salvarla, si offre di guidarli al sicuro
attraverso il Labirinto di Rovi. <em>(Nota per il GM: la sorellastra è Arla, chiusa nella dispensa della Cucina
del Maniero.)</em></li>
<li>Uno scrigno per i vincitori contiene una minuscola {IT("Lancia Verde")}.</li>
</ul>
"""))

P.append(("Il Maniero: Atrio", f"""
{box("Atrio del Maniero", "<p><em>Fogliame autunnale. Tante gabbie per uccelli, pile di pergamene piene di bozze di voti nuziali.</em></p>")}
<ul>
<li>Gli uccelli imitano voci rubate in giro per Hopkirk, compresi frammenti delle conversazioni degli eroi.</li>
<li>I «voti» ({dc("Arcano", "Arcana", 14)}: non sono voti, ma un <strong>incantesimo di evocazione</strong>, uno che
NON deve essere completato):</li>
</ul>
{box("I voti", "<p><em>«Con quest'anello, tuoi saremo,<br/>tra ombra e splendore legati resteremo.<br/>"
"Nel meglio, nel sommo, in eterno gridiamo:<br/>varca il velo, o Sposa di Smeraldo, ti chiamiamo!»</em></p>")}
<ul>
<li>In un piccolo giardino esterno, un gremlin «troppo occupato per parlare» scrive inviti sotto un albero pieno di
uccelli. Ne finisce uno e lo consegna a un corvo, che prende il volo.</li>
<li>Porte verso la <strong>Cucina del Maniero</strong> o la <strong>Stanza degli Ospiti</strong>.</li>
<li><em>(Nota per il GM: se il gruppo salta la Stanza degli Ospiti, gli uccelli ripetono le voci dei suoceri:
«Alla cappella! Alla cappella! Che gli sposi non si muovano!».)</em></li>
</ul>
"""))

P.append(("Il Maniero: Cucina", f"""
{box("Cucina del Maniero", "<p><em>Un caos angusto di glassa e nastri.</em></p>")}
<p>Battle map: {SCN("cucina", "Cucina del Maniero")} (si entra dalla porta in basso; la stanza a destra, con gli scaffali, è la dispensa con la trappola di cardi; in alto c'è la sala da pranzo con il tavolo del banchetto).</p>
<ul>
<li>Cuochi fatati corrono qua e là cercando di domare una violenta torta nuziale, e fuggono all'arrivo degli eroi.
Attaccano <strong>3 {ACT("Utensile Stregato", "Utensili Stregati")} per eroe</strong> e una {ACT("Torta Stregata")}!
Lì vicino, dei topi giacciono intontiti, gonfi di formaggio, zampettando a vuoto. Applaudono pigramente la vittoria del
gruppo.</li>
<li>I topi chiedono aiuto per procurarsi altro formaggio, nella dispensa chiusa a chiave. Se il gruppo è gentile, i topi
avvertono della trappola (dando <strong>vantaggio</strong>). Altrimenti tacciono e ridono quando scatta.</li>
<li><strong>Trappola di cardi.</strong> La porta della dispensa è ricoperta di cardi. Si disinnesca con il fuoco o con
una {dc("Natura", "Naturecraft", 12)}. Se viene toccata: tiro salvezza di <strong>DES CD 12</strong> per tutti i
presenti; se fallisce, [[/r 2d6]] danni mentre i cardi si conficcano nella pelle. Si rimuovono con cura con una
prova di <strong>Finezza/Esame</strong> (Finesse/Examination) CD 14, oppure strappandoli, subendo altri 2d6 danni.</li>
<li><strong>Nella dispensa:</strong> Arla, apprendista fornaia, era stata chiusa qui per aver «rovinato il divertimento».
Riconoscente, condivide ciò che ha sottratto dagli scaffali: 1 Pozione di Guarigione (compendio Nimble) e un vassoio di
{IT("Biscotti di Arla", "biscotti")} (1 per eroe, ognuno vale come un Dado Vita). Arla chiede di trovare suo padre
Pampo, rinchiuso lì vicino per essersi rifiutato di festeggiare: «Lui saprà come farli uscire!»</li>
</ul>
{box("Nota per il GM: la sorellastra di Tarwin", "<p>Arla è la sorellastra che Tarwin ha chiesto di salvare (stessa madre, "
"padri diversi: Pampo è il padre di lei, non di lui). Se Tarwin accompagna il gruppo, il ritrovamento chiude la sua "
"promessa; altrimenti Arla chiede di portargli un messaggio all'Arena.</p>")}
"""))

P.append(("Il Maniero: Stanza degli Ospiti", f"""
{box("Stanza degli Ospiti", "<p><em>Stanze nobiliari trasformate in prigione. Una parete gremita di cento chiavi.</em></p>")}
<ul>
<li>I paesani indicano e gridano, suggerendo chiavi diverse e implorando di essere liberati. Con un
<strong>100</strong> su [[/r 1d100]] gli eroi trovano quella giusta. Una prova di <strong>Potenza</strong> (Might)
CD 20 può forzare la serratura, una di <strong>Finezza</strong> (Finesse) CD 18 può scassinarla.</li>
<li><strong>Il signor Pampo</strong> (l'amato fabbro) può invece indicare quella giusta, se glielo si chiede (l'ha fatta
lui, ma è scoraggiato e imbronciato). Rivela il suo ruolo in quanto sta accadendo: è stato costretto a forgiare le
sbarre della prigione e gli <strong>anelli nuziali incisi di rune</strong>, con la promessa di riunirsi alla sua
famiglia. Non ne conosce lo scopo, ma devono essere importanti per il piano della Zia e dello Zio.</li>
<li>Chiede notizie della sua famiglia, poi riaccompagna i paesani alla Via Verde, ansioso di armare la resistenza di
Lyra.</li>
</ul>
{box("Nota per il GM: verso la Cappella", "<p>Il pieghevole non dice come gli eroi arrivino alla Cappella. Pampo lo sa: "
"«Gli anelli li ho consegnati io, alla cappella dietro il maniero. Gli sposi erano già lì, immobili. E quella luce verde "
"cresceva ogni giorno». Indica il sentiero sulla collina.</p>")}
"""))

P.append(("Cappella di Hopkirk", f"""
{box("Cappella di Hopkirk", "<p><em>Una cerimonia nuziale, congelata nel tempo.</em></p>")}
<p>Battle map: {SCN("cappella", "Cappella di Hopkirk")} (i fidanzati sono davanti all'altare, sul tappeto rosso). Lo sfondo è la variante notturna con le lanterne della festa; nella cartella <code>modules/emerald-vow-it/assets</code> ci sono anche giorno, notte, notte con fuochi fatui, neve e neve di notte (<code>cursed-chapel-*.jpg</code>): cambiale dalla configurazione della scena.</p>
<ul>
<li>I due fidanzati sono in piedi in un cerchio di rune, congelati nel tempo. Dietro l'altare, la
{ACT(IN)} e lo {ACT(UN)} della sposa presiedono un rituale in corso: la loro patrona, la Sposa di Smeraldo, si manifesta
lentamente davanti a loro.</li>
<li><strong>Gli sposi.</strong> Restano congelati finché indossano gli anelli nuziali, che si possono togliere con
un'azione. Una volta liberi, passano i turni a proteggersi a vicenda o ad <strong>Aiutare</strong> gli eroi contro i
Suoceri. «Questo matrimonio doveva essere per noi; i nostri voti sono di vendetta!»</li>
<li>Alla sconfitta di un Suocero: «Che liberazione! Voi non siete la mia famiglia: lui/lei lo è!»</li>
</ul>
{box("I Suoceri (Duo Leggendario)", f"<p>{ACT(IN)} e {ACT(UN)}: 100 PF ciascuno. Dopo il turno di ogni eroe agisce uno "
"dei due. <strong>Protezione Runica:</strong> entrambi hanno armatura Pesante finché gli sposi non vengono liberati.</p>"
"<p><strong>Adattare al gruppo:</strong> i 100 PF valgono per 4 eroi e, a differenza degli altri incontri, non scalano "
"da soli. Usa <strong>25 PF per eroe</strong> ciascuno: 3 eroi 75, 5 eroi 125, 6 eroi 150. Modifica i PF sulle schede "
"prima dello scontro.</p>")}
"""))

P.append(("Epilogo", f"""
<ul>
<li>Con il rituale interrotto, il resto dei suoceri viene cacciato dagli abitanti, ora rinfrancati. Gli animali tornano
mansueti, ancora impigliati nei nastri.</li>
<li>Si celebra una vera cerimonia (sobria, senza musica, e NIENTE balli!), con scuse da tutte le parti.</li>
<li>Grato per la famiglia ritrovata, Pampo si offre di fondere gli anelli nuziali in un
{IT("Amuleto degli Anelli Runici", "amuleto")} della forma che preferiscono. Mentre lo si indossa, una volta al giorno,
si evita qualsiasi magia che influenzerebbe la mente, e se ne conosce la fonte.</li>
<li>Lyra libera una stanza al Gatto Errante, nel caso gli eroi ne abbiano mai bisogno.</li>
</ul>
"""))

P.append(("Tesori", f"""
<ul>
<li>{IT("Rosa della Danzatrice")}: mentre sei Morente, tiro salvezza di DES (invece che di FOR) per agire senza subire
una Ferita. Ogni uso cade un petalo. Parte con d10 petali. <em>(Sfida di ballo, Via Verde.)</em></li>
<li>{IT("Boccale del Campione")}: 1/riposo sicuro, bevi e fai un TS di FOR con svantaggio: PF temporanei pari al
risultato. <em>(Sfida di mangiate, Via Verde.)</em></li>
<li>{IT("Bouquet Ammaliante")}: lanciato, si sfalda ma stordisce un bersaglio. <em>(Via Vecchia.)</em></li>
<li>{IT("Lancia Verde")}: 1/riposo sicuro, i piccoli animali vicini compiono l'azione Aiutare ogni turno finché il
portatore non fallisce un tiro. <em>(L'Arena.)</em></li>
<li>{IT("Tacco di Smeraldo")}: fracassalo e tutti i presenti ballano, cantano e festeggiano per un breve periodo.</li>
<li>{IT("Campanelli Bizzarri")}: scuotili e ogni strumento vicino suona da solo alla perfezione.</li>
<li>{IT("Gioielli tra i Detriti")} (50 mo), {IT("Biscotti di Arla")}, 1 Pozione di Guarigione,
{IT("Amuleto degli Anelli Runici")}.</li>
</ul>
<p><em>Il pieghevole non dice dove si trovano il Tacco di Smeraldo e i Campanelli Bizzarri: piazzali dove preferisci
(per esempio tra le bozze dei voti nell'Atrio, o in tasca ai Suoceri).</em></p>
"""))

# ritratti dei PNG: build/token/png-*.svg, fatti con build/mktoken.py
POR = lambda f: f'<img src="{A}/token/{f}.svg" width="56" height="56" style="vertical-align:middle;border:none;margin:2px 6px 2px 0" />'
P.append(("Personaggi", f"""
<ul style="list-style:none;padding-left:0">
<li>{POR("png-merrin")}{POR("png-drayna")}<strong>{ACT("Merrin")} e {ACT("Drayna")}</strong>: i fidanzati. Drayna è mezza fata (pelle ambrata, occhi castani). Congelati nella
Cappella; una volta liberi si ribellano ai Suoceri.</li>
<li>{POR("zia-fatata")}{POR("zio-fatato")}<strong>{ACT(IN)} e {ACT(UN)}</strong>: i parenti fatati di Drayna, sacerdoti della Sposa di Smeraldo.</li>
<li>{POR("png-lyra")}<strong>{ACT('Lyra')}</strong>: oste del Gatto Errante, anima della resistenza.</li>
<li>{POR("png-tafeo")}<strong>{ACT('Tafeo')}</strong>: bardo, canta una canzone che non sa di conoscere.</li>
<li>{POR("png-madre-dello-sposo")}<strong>{ACT('La madre dello sposo')}</strong>: in Cantina, convinta (a torto) che Drayna abbia stregato il figlio.</li>
<li>{POR("png-tarwin")}<strong>{ACT('Tarwin')}</strong>: ranger, salvato all'Arena; guida attraverso il Labirinto di Rovi. Cerca la sorellastra Arla.</li>
<li>{POR("png-arla")}<strong>{ACT('Arla')}</strong>: apprendista fornaia, rinchiusa nella dispensa; sorellastra di Tarwin, figlia di Pampo.</li>
<li>{POR("png-pampo")}<strong>{ACT('Pampo')}</strong>: fabbro, padre di Arla; ha forgiato le sbarre e gli anelli runici.</li>
<li>{POR("png-sandals")}<strong>{ACT('Sandals')}</strong>: calzolaio ambulante, incontrato in viaggio.</li>
</ul>
"""))

JID = did("journal-main")
pages = [page(n, h, (i + 1) * 100000) for i, (n, h) in enumerate(P)]
journal = [{"_id": JID, "name": "Il Voto di Smeraldo", "folder": F["JournalEntry"], "sort": 0,
            "pages": pages, "ownership": {"default": 0}, "flags": {}},
           {"_id": did("journal-invite"), "name": "Invito di Nozze (per i giocatori)", "folder": F["JournalEntry"],
            "sort": 1, "ownership": {"default": 2}, "flags": {},
            "pages": [page("Invito", box("Carissimi amici e vicini di Hopkirk,",
                "<p><em>siete cordialmente invitati all'unione di Merrin e Drayna! Venite a condividere canti, banchetti e "
                "allegria, perché la festa durerà finché ogni cuore non sarà colmo, ogni voce roca e ogni anima "
                "traboccante di felicità.</em></p><p><em>Che la loro gioia non abbia mai fine!</em></p>"), 100000),
                      {"_id": did("page-cover"), "name": "Copertina", "type": "image", "sort": 200000,
                       "title": {"show": False, "level": 1}, "src": f"{A}/cover.png",
                       "image": {"caption": "Il Voto di Smeraldo"}, "ownership": {"default": -1}, "flags": {}}] +
                     # handout illustrati (build/handout.py); cartello e mappa restano nascosti finché il GM non li mostra
                     [{"_id": did("page-" + key), "name": name, "type": "image", "sort": sort,
                       "title": {"show": True, "level": 1}, "src": src, "image": {"caption": cap},
                       "ownership": {"default": own}, "flags": {}} for key, name, src, cap, sort, own in HANDOUTS]}]

# ---------------------------------------------------------------- scena
PG = {p["name"]: p["_id"] for p in pages}
pins = [("Il Maniero: Atrio", 760, 230), ("Il Maniero: Cucina", 820, 270), ("Il Maniero: Stanza degli Ospiti", 700, 270),
        ("Cappella di Hopkirk", 650, 150), ("L'Arena", 790, 500), ("Via Vecchia", 560, 650),
        ("Il Gatto Errante", 830, 740), ("La Cantina", 860, 790), ("Via Verde", 760, 890),
        ("Borgo Vuoto", 440, 1090), ("Incontri di viaggio", 300, 1150)]
LV = "defaultLevel0000"  # id del livello predefinito V14: Foundry lo rigenera con questo id se migra la scena
# Sulla mappa (896x1195) una persona occupa ~8 px: scena x6 con griglia 50 => 1 quadretto (1,5 m) ~ 8 px di mappa.
S, G = 6, 50
notes = [{"_id": did("note" + n), "entryId": JID, "pageId": PG[n], "x": x * S, "y": y * S, "iconSize": 100,
          "texture": {"src": "icons/svg/book.svg", "tint": "#2e8b57"}, "text": n, "fontSize": 64,
          "textColor": "#ffffff", "levels": [LV], "flags": {}} for n, x, y in pins]

# mostri dei tre combattimenti (battlemaps.py), per 4 eroi (le schede sono tarate su 4), nascosti ai giocatori
BY_NAME = {a["name"]: a for a in actors}

def token(key, name, cx, cy, grid):  # cx, cy: centro in px di scena
    a = BY_NAME[name]; pt = a["prototypeToken"]
    return {**pt, "_id": did(f"token{key}{name}"), "actorId": a["_id"], "hidden": True, "level": LV,
            "x": round(cx - pt["width"] * grid / 2), "y": round(cy - pt["height"] * grid / 2), "flags": {}}

# tipi di luce: raggio fioco/pieno in ft, colore, intensità, animazione; walls=False per il braciere in cima alla torre
LIGHT = {"fuoco": (30, 15, "#ff8a2b", 0.45, "torch", True), "candela": (10, 5, "#ffb860", 0.35, "flame", True),
         "lanterna": (20, 10, "#ffc47a", 0.4, "torch", True), "lampada": (40, 20, "#ffb45a", 0.4, "torch", True),
         "braciere": (60, 30, "#ff9a3c", 0.45, "torch", False), "fata": (10, 3, "#7fd8ff", 0.5, "fairy", True),
         "magia": (15, 5, "#8fc7ff", 0.5, "pulse", True)}

def light(key, i, kind, x, y):
    dim, bright, color, alpha, anim, walls = LIGHT[kind]
    return {"_id": did(f"light{key}{i}"), "x": x, "y": y, "elevation": 0, "levels": [LV], "rotation": 0,
            "walls": walls, "vision": False, "hidden": False, "locked": False, "flags": {},
            "config": {"dim": dim, "bright": bright, "color": color, "alpha": alpha,
                       "animation": {"type": anim, "speed": 3, "intensity": 3, "reverse": False}}}

def scene(key, name, w, h, img, grid, gtype, notes, tokens, walls=(), lights=(), darkness=0):
    return {"_id": did("scene-" + key), "name": name, "navName": name, "folder": F["Scene"],
            "navigation": True, "width": w, "height": h, "padding": 0,  # con padding Foundry sposta lo sfondo ma non le note
            "grid": {"type": gtype, "size": grid, "distance": 5, "units": "ft"},
            "tokenVision": False, "initialLevel": LV,
            # senza coreVersion Foundry migra la scena come pre-V14 e ricostruisce i livelli da questi campi
            "_stats": {"coreVersion": "14.370"},
            "background": {"src": f"{A}/{img}"}, "backgroundColor": "#e9dcc0",
            "levels": [{"_id": LV, "name": name, "sort": 0, "background": {"color": "#e9dcc0", "src": f"{A}/{img}"},
                        "textures": {"fit": "fill"}, "flags": {}}],
            "environment": {"darknessLevel": darkness},
            "notes": notes, "tokens": tokens, "walls": list(walls), "lights": list(lights), "flags": {}}

# PNG sulla mappa del villaggio, accanto al segnaposto del loro luogo (px di mappa)
TOWN_NPCS = [("Lyra", 818, 728), ("Tafeo", 842, 728), ("La madre dello sposo", 872, 800), ("Tarwin", 802, 512),
             ("Pampo", 712, 282), ("Sandals", 312, 1162)]
scenes = [scene("hopkirk", "Hopkirk", 896 * S, 1195 * S, "hopkirk-map.png", G, 0, notes,
                [token(f"hopkirk{i}", n, x * S, y * S, G) for i, (n, x, y) in enumerate(TOWN_NPCS)])]

from battlemaps import MAPS
for m in MAPS:
    k, g = m["scale"], m["grid"]  # unità di coordinata -> px di scena; px per quadretto
    walls = [{"_id": did(f"wall{m['key']}{i}"), "c": [round(v * k) for v in c], "door": int(i >= len(m["segs"])),
              "levels": [LV], "flags": {}} for i, c in enumerate(m["segs"] + m["doors"])]
    pg, nx, ny = m["note"]
    note = {"_id": did("note" + m["key"]), "entryId": JID, "pageId": PG[pg], "x": round(nx * k), "y": round(ny * k),
            "iconSize": 60, "texture": {"src": "icons/svg/book.svg", "tint": "#2e8b57"}, "text": pg, "fontSize": 32,
            "textColor": "#ffffff", "levels": [LV], "flags": {}}
    toks = [token(f"{m['key']}{i}", n, x * k, y * k, g) for i, (n, x, y) in enumerate(m["tokens"])]
    scenes.append(scene(m["key"], m["name"], m["w"] * k, m["h"] * k, m["img"], g, 1, [note], toks, walls,
                        [light(m["key"], i, *l) for i, l in enumerate(m["lights"])], m["darkness"]))


# ---------------------------------------------------------------- musica (Kevin MacLeod, CC BY 4.0: va citato)
MUSIC = {"hopkirk": ("Folk Round", "folk-round.mp3"), "arena": ("Five Armies", "five-armies.mp3"),
         "cucina": ("Monkeys Spinning Monkeys", "monkeys-spinning-monkeys.mp3"), "cappella": ("Midnight Tale", "midnight-tale.mp3")}
PL = did("playlist")
sounds = [{"_id": did("sound" + key), "name": title, "path": f"{A}/musica/{f}", "repeat": True, "volume": 0.5, "sort": i,
           "description": f'"{title}" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0 License',
           "flags": {}} for i, (key, (title, f)) in enumerate(MUSIC.items())]
playlists = [{"_id": PL, "name": "Il Voto di Smeraldo", "folder": F["Playlist"], "mode": 0, "channel": "music", "fade": 2000,
              "sorting": "m", "sort": 0, "sounds": sounds, "flags": {},
              "description": "Musica di Kevin MacLeod (incompetech.com), licenza CC BY 4.0."}]
# suoni ambientali (BigSoundBank, CC0): (file, x, y in px di scena, raggio in ft, volume, attenuati dai muri)
SFX = {"hopkirk": [("mercato.ogg", 760 * S, 890 * S, 60, 0.3, True), ("folla.ogg", 790 * S, 500 * S, 50, 0.3, True)],
       "arena": [("folla.ogg", 3200, 3200, 140, 0.35, False)],  # copre tutta l'arena, torre compresa
       "cucina": [("fuoco.ogg", 1400, 689, 20, 0.4, True), ("fuoco.ogg", 211, 1611, 20, 0.4, True),
                  ("pentola.ogg", 260, 1611, 15, 0.3, True)],
       "cappella": [("grilli.ogg", x, y, 50, 0.3, True) for x, y in ((300, 300), (1700, 250), (300, 1200), (1700, 1250))] +
                   [("allocchi.ogg", 240, 360, 60, 0.3, True)]}
SCENE_BASE = {"hopkirk": "hopkirk", **{m["key"]: m.get("base", m["key"]) for m in MAPS}}
for sc in scenes:  # attivando la scena parte il suo brano
    own = next(k for k in SCENE_BASE if sc["_id"] == did("scene-" + k)); key = SCENE_BASE[own]  # varianti: musica e suoni della base
    sc["playlist"], sc["playlistSound"] = PL, did("sound" + key)
    sc["sounds"] = [{"_id": did(f"amb{own}{i}"), "name": f[:-4].capitalize(), "x": x, "y": y, "elevation": 0, "levels": [LV],
                     "radius": r, "path": f"{A}/suoni/{f}", "repeat": True, "volume": v, "walls": w, "easing": True,
                     "hidden": False, "locked": False, "flags": {}} for i, (f, x, y, r, v, w) in enumerate(SFX[key])]
    assert all(0 <= a["x"] <= sc["width"] and 0 <= a["y"] <= sc["height"] for a in sc["sounds"]), key

# ---------------------------------------------------------------- adventure + manifest
adventure = {"_id": did("adventure"), "name": "Il Voto di Smeraldo", "img": f"{A}/cover.png",
             "caption": "Un'avventura fiabesca per eroi di livello 6",
             "description": "<p>Mandate all'aria il matrimonio perfetto! A Hopkirk la festa di nozze di Merrin e Drayna "
                            "non finisce mai, e i parenti fatati della sposa stanno evocando la Sposa di Smeraldo.</p>"
                            "<p>Contiene: diario dell'avventura in italiano, mappa di Hopkirk con segnaposto, battle map di Arena, Cucina e Cappella con luci, musica e suoni ambientali, 5 mostri, "
                            "14 personaggi pregenerati di livello 6, 9 PNG, 10 oggetti, 2 tabelle casuali e handout illustrati per i giocatori.</p>",
             "actors": actors, "items": items, "journal": journal, "scenes": scenes, "tables": tables,
             "folders": folders, "combats": [], "macros": [], "cards": [], "playlists": playlists,
             "folder": None, "sort": 0, "flags": {}}

manifest = {"id": MOD, "title": "Il Voto di Smeraldo (Nimble, ITA)",
            "description": "<p>The Emerald Vow, avventura one-shot per Nimble 2E, tradotta in italiano: "
                           "diario, mappa, mostri, tesori e tabelle.</p>",
            "version": "1.2.4",
            "manifest": "https://raw.githubusercontent.com/digennarot/emerald-vow-it/main/emerald-vow-it/module.json",
            "download": "https://github.com/digennarot/emerald-vow-it/releases/download/v1.2.4/emerald-vow-it-1.2.4.zip",
            "compatibility": {"minimum": "14", "verified": "14.370"},
            "authors": [{"name": "Conversione personale"}],
            "languages": [], "esmodules": [],
            "relationships": {"systems": [{"id": "nimble", "type": "system", "compatibility": {}}]},
            "packs": [{"name": "avventura", "label": "Il Voto di Smeraldo", "path": "packs/avventura",
                       "type": "Adventure", "system": "nimble",
                       "ownership": {"PLAYER": "NONE", "ASSISTANT": "OWNER"}}],
            "packFolders": [{"name": "Il Voto di Smeraldo", "color": "#1f6b4f", "packs": ["avventura"]}]}

# ---------------------------------------------------------------- verifiche e scrittura
missing = [p for p in used_icons if not (ICONS / p).exists()]
assert not missing, f"icone mancanti: {missing}"
ids = [d["_id"] for d in actors + items + journal + scenes + tables + folders + playlists + sounds]
assert len(ids) == len(set(ids)), "id duplicati"
assert all(n in PG for n, *_ in pins)

(OUT / "assets").mkdir(parents=True, exist_ok=True)
(OUT / "src").mkdir(exist_ok=True)
shutil.copy(IMG / "cover.png", OUT / "assets" / "cover.png")
(OUT / "assets" / "musica").mkdir(exist_ok=True)
for _, f in MUSIC.values():
    shutil.copy(Path(__file__).parent / "musica" / f, OUT / "assets" / "musica" / f)
shutil.copytree(Path(__file__).parent / "token", OUT / "assets" / "token", dirs_exist_ok=True)
shutil.copytree(Path(__file__).parent / "handout", OUT / "assets" / "handout", dirs_exist_ok=True)
(OUT / "assets" / "suoni").mkdir(exist_ok=True)
for f in {f for v in SFX.values() for f, *_ in v}:
    shutil.copy(Path(__file__).parent / "suoni" / f, OUT / "assets" / "suoni" / f)
shutil.copy(IMG / "hopkirk-map.png", OUT / "assets" / "hopkirk-map.png")
for m in MAPS:
    for f in m["files"]:
        shutil.copy(Path(__file__).parent / "mappe" / f, OUT / "assets" / f)
(OUT / "module.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "src" / "adventure.json").write_text(json.dumps(adventure, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"ok: {len(actors)} attori, {len(items)} oggetti, {len(pages)} pagine, {len(tables)} tabelle, {len(notes)} segnaposto")
