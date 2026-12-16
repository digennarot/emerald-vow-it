# Il Voto di Smeraldo (Nimble, ITA)

Modulo Foundry VTT V14 (build 14.370) per il sistema **Nimble** (0.11.x): l'avventura *The Emerald Vow* tradotta in italiano, per eroi di livello 6.

Uso personale: contiene il testo tradotto di un'avventura commerciale e mappe di terzi. Non ridistribuire: il repository va tenuto privato.

## Installazione

Con il repository privato l'installazione dal link del manifest non funziona. Scarica lo zip della release (o la cartella `emerald-vow-it/`) ed estrailo in `Data/modules/` di Foundry.

## Contenuto

Il compendio Adventure `emerald-vow-it.avventura` contiene:

- un diario con 15 pagine per il GM e un handout per i giocatori;
- la mappa di Hopkirk, con 11 segnaposto e i mostri dell'Arena;
- due battle map con muri, porte e mostri nascosti: la Cucina del Maniero (sala da pranzo, cucina e dispensa ritagliate dal piano terra di *Blackbriar Manor* di Dread Maps) e la Cappella di Hopkirk (mappa *Cursed Chapel* in 6 varianti: notte con lanterne, giorno, notte, notte con fuochi fatui, neve, neve di notte);
- 5 mostri: la Zia e lo Zio Fatati, la Fata, la Fata Burlona, la Torta Stregata e l'Utensile Stregato;
- 4 personaggi pregenerati di livello 6: Brunna (Giuramentata), Ilvenor (Maga), Pip (Baro) e Tobia (Tessicanto);
- 10 oggetti e 2 tabelle casuali.

## Struttura

- `emerald-vow-it/`: il modulo pronto. Va copiato in `Data/modules/`.
- `build/build.py`: genera `module.json` e `src/adventure.json`.
  - Uso: `python build/build.py emerald-vow-it <cartella immagini> "<app Foundry>/public"`
- `build/battlemaps.py`: muri, porte, mostri e segnaposto delle due battle map.
- `build/mappe/`: le immagini delle battle map, solo per uso personale.
  - `cucina-blackbriar.jpg`: ritaglio di *Blackbriar Manor* di [Dread Maps](https://dreadmaps.itch.io/blackbriar-manor), scaricata gratis da itch.io; la pagina non indica una licenza.
  - `cursed-chapel-*.jpg`: *Cursed Chapel*; autore e licenza non indicati nel PDF di origine.
- `build/pack.cjs`: compila il pacchetto LevelDB.
  - Uso: `node build/pack.cjs emerald-vow-it "<app Foundry>"`
  - Se esiste già `packs/avventura`, cancellalo prima di lanciarlo.
- `build/pregenerati.json`: i quattro eroi esportati dal mondo. Sono stati creati e fatti salire di livello con gli strumenti di Nimble.
