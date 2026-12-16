# Il Voto di Smeraldo (Nimble, ITA)

Modulo Foundry VTT V14 (build 14.370) per il sistema **Nimble** (0.11.x): l'avventura *The Emerald Vow* tradotta in italiano, per eroi di livello 6.

Uso personale: contiene il testo tradotto di un'avventura commerciale. Non ridistribuire.

## Contenuto

Il compendio Adventure `emerald-vow-it.avventura` contiene:

- un diario con 15 pagine per il GM e un handout per i giocatori;
- la mappa di Hopkirk, con 11 segnaposto;
- 5 mostri: la Zia e lo Zio Fatati, la Fata, la Fata Burlona, la Torta Stregata e l'Utensile Stregato;
- 4 personaggi pregenerati di livello 6: Brunna (Giuramentata), Ilvenor (Maga), Pip (Baro) e Tobia (Tessicanto);
- 10 oggetti e 2 tabelle casuali.

## Struttura

- `emerald-vow-it/`: il modulo pronto. Va copiato in `Data/modules/`.
- `build/build.py`: genera `module.json` e `src/adventure.json`.
  - Uso: `python build/build.py emerald-vow-it <cartella immagini> "<app Foundry>/public"`
- `build/pack.cjs`: compila il pacchetto LevelDB.
  - Uso: `node build/pack.cjs emerald-vow-it "<app Foundry>"`
  - Se esiste già `packs/avventura`, cancellalo prima di lanciarlo.
- `build/pregenerati.json`: i quattro eroi esportati dal mondo. Sono stati creati e fatti salire di livello con gli strumenti di Nimble.
