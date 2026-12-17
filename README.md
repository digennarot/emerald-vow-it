# Il Voto di Smeraldo (Nimble, ITA)

Modulo Foundry VTT V14 (build 14.370) per il sistema **Nimble** (0.11.x): l'avventura *The Emerald Vow* tradotta in italiano, per eroi di livello 6.

Uso personale: contiene il testo tradotto di un'avventura commerciale e mappe di terzi. Non ridistribuire: il repository va tenuto privato.

## Installazione

Con il repository privato l'installazione dal link del manifest non funziona. Scarica lo zip della release (o la cartella `emerald-vow-it/`) ed estrailo in `Data/modules/` di Foundry.

## Contenuto

Il compendio Adventure `emerald-vow-it.avventura` contiene:

- un diario con 15 pagine per il GM e un diario per i giocatori con l'invito (testo e illustrato), il cartello «Solo invitati!» del ponte levatoio e la mappa di Hopkirk senza segnaposto;
- la mappa di Hopkirk, con 11 segnaposto collegati al diario;
- tre battle map con muri, porte, luci e mostri nascosti: l'Arena (colosseo di *Arena — Colosseum Battlemap Set* di THET1ME, in due scene: sera e notte), la Cucina del Maniero (sala da pranzo, cucina e dispensa ritagliate dal piano terra di *Blackbriar Manor* di Dread Maps) e la Cappella di Hopkirk (mappa *Cursed Chapel* in 6 varianti: notte con lanterne, giorno, notte, notte con fuochi fatui, neve, neve di notte);
- una playlist "Il Voto di Smeraldo" con un brano per scena, che parte da solo quando attivi la scena;
- suoni ambientali posizionati: mercato e folla a Hopkirk, folla nell'Arena, fuoco e pentola in Cucina, grilli e allocchi attorno alla Cappella;
- 9 schede semplici per i PNG (cartella «Personaggi non giocanti»), con ritratto e token amichevole, collegate dalla pagina Personaggi e già piazzate (nascoste) sulle mappe;
- 5 mostri, con token illustrati: la Zia e lo Zio Fatati, la Fata, la Fata Burlona, la Torta Stregata e l'Utensile Stregato;
- 14 personaggi pregenerati di livello 6: Brunna (Giuramentata), Ilvenor (Maga), Pip (Baro) e Tobia (Tessicanto), più dieci nuovi: Gisella, Oreste e Bartolomea (Berserker), Dorian e Elsbeth (Comandanti), Ruggero, Nerina e Lupo (Cacciatori), Zefira e Ottavio (Zefiri);
- 10 oggetti e 2 tabelle casuali.

## Struttura

- `emerald-vow-it/`: il modulo pronto. Va copiato in `Data/modules/`.
- `build/build.py`: genera `module.json` e `src/adventure.json`.
  - Uso: `python build/build.py emerald-vow-it <cartella immagini> "<app Foundry>/public"`
- `build/battlemaps.py`: muri, porte, luci, mostri e segnaposto delle tre battle map.
- `build/mappe/`: le immagini delle battle map, solo per uso personale.
  - `cucina-blackbriar.jpg`: ritaglio di *Blackbriar Manor* di [Dread Maps](https://dreadmaps.itch.io/blackbriar-manor), scaricata gratis da itch.io; la pagina non indica una licenza.
  - `cursed-chapel-*.jpg`: *Cursed Chapel*; autore e licenza non indicati nel PDF di origine.
  - `arena-sera.png`, `arena-notte.png`: livello superiore del colosseo di *Arena — Colosseum Battlemap Set* di [THET1ME](https://thet1me.itch.io/arena-battlemaps), gratis su itch.io; licenza: uso libero al tavolo, in streaming e nelle avventure pubblicate, vietato rivendere i file.
- `build/musica/`: i brani della playlist, di Kevin MacLeod ([incompetech.com](https://incompetech.com)), licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): *Folk Round* (Hopkirk), *Five Armies* (Arena), *Monkeys Spinning Monkeys* (Cucina), *Midnight Tale* (Cappella).
- `build/suoni/`: suoni ambientali di Joseph Sardin, [BigSoundBank.com](https://bigsoundbank.com), licenza CC0: *Outdoor Market #1*, *Crowd of 50-60 People #1*, *Fireplace #2*, *Big broth in a pot*, *Nocturnal insect #2*, *Tawny Owls*.
- `build/handout.py`: disegna gli handout illustrati in `build/handout/` (Pillow e font di Windows).
- `build/token/`: token dei mostri e dei pregenerati, ritratti dei PNG (`png-*`) composti dai disegni di [game-icons.net](https://game-icons.net), licenza [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/): *Woman Elf Face*, *Wizard Face*, *Dwarf Face*, *Bow Tie*, *Tiara*, *Harp*, *Pearl Necklace*, *Archer*, *Cook*, *Blacksmith*, *Sandal*, *Viking Helmet*, *Rabbit*, *Robin Hood Hat*, *Mighty Force* di Delapouite; *Fairy*, *Imp Laugh*, *Cake Slice*, *Evil Fork*, *Magic Swirl*, *Hood*, *Lyre*, *Beer Stein*, *Bloody Sword*, *Shield Echoes*, *Bowman*, *Wolf Head*, *Lightning Trio*, *Axe Swing* di Lorc. Si rigenerano con `build/mktoken.py`.
- `build/pack.cjs`: compila il pacchetto LevelDB.
  - Uso: `node build/pack.cjs emerald-vow-it "<app Foundry>"`
  - Se esiste già `packs/avventura`, cancellalo prima di lanciarlo.
- `build/pregenerati.json`: i primi quattro eroi esportati dal mondo, creati e fatti salire di livello con gli strumenti di Nimble; i dieci nuovi sono costruiti con i dati di classe del repo ufficiale del sistema ([Nimble-Co/FoundryVTT-Nimble](https://github.com/Nimble-Co/FoundryVTT-Nimble)). Controlla la licenza del sistema prima di pubblicare il modulo.
