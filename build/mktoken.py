# uso: python -I build/mktoken.py <cartella con gli svg di game-icons.net> build/token
# compone token rotondi: sfondo sfumato, anello, disegno bianco di game-icons.net (CC BY 3.0)
import re, sys, pathlib
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
T = {  # file: (disegno, colore chiaro, colore scuro, anello)
    "zia-fatata": ("woman-elf-face", "#f7a8d8", "#8e2a6b", "#e8c25a"),
    "zio-fatato": ("wizard-face", "#8fdc9a", "#1f6b3a", "#e8c25a"),
    "fata": ("fairy", "#9ff1e6", "#147a78", "#d9f7f2"),
    "fata-burlona": ("imp-laugh", "#c9a3f5", "#4b2381", "#9be27a"),
    "torta-stregata": ("cake-slice", "#ffe0b8", "#b8323c", "#7a2a1a"),
    "utensile-stregato": ("evil-fork", "#d5dbe3", "#3c4654", "#8a95a5"),
    # pregenerati
    "brunna-martellodoro": ("dwarf-face", "#9cc4ff", "#1d3f7a", "#e8c25a"),
    "ilvenor-foglialuna": ("magic-swirl", "#ffb37a", "#8a2f12", "#e8c25a"),
    "pip-tascalesta": ("hood", "#d8c49a", "#5a4024", "#e8c25a"),
    "tobia-cantastorie": ("lyre", "#ffe58a", "#a36a00", "#e8c25a"),
    # pregenerati di livello 6 con classi Nimble (sistema ufficiale)
    "gisella-spaccaroccia": ("bloody-sword", "#ff9a8a", "#7a1212", "#e8c25a"),
    "oreste-ventofreddo": ("viking-helmet", "#bcd7ff", "#2a3f66", "#e8c25a"),
    "dorian-muroscuro": ("shield-echoes", "#e0e6ef", "#3a4a5e", "#e8c25a"),
    "elsbeth-bandieralta": ("bowman", "#c8f0a0", "#2f5a1a", "#e8c25a"),
    "ruggero-pelonero": ("rabbit", "#f2d39b", "#7b5420", "#e8c25a"),
    "nerina-fiordisoffi": ("robin-hood-hat", "#c7b4ff", "#3d2a73", "#e8c25a"),
    "lupo-sottobosco": ("wolf-head", "#b9e3c0", "#2a5a3c", "#e8c25a"),
    "zefira-lampodimare": ("lightning-trio", "#ffe9a6", "#7a5c00", "#e8c25a"),
    "ottavio-nebbiamarina": ("mighty-force", "#c4cbd6", "#2a3038", "#e8c25a"),
    "bartolomea-campanaccia": ("axe-swing", "#ffc9a8", "#7a3a1a", "#e8c25a"),
    # ritratti dei PNG (pagina Personaggi), bordo argento
    "png-merrin": ("bow-tie", "#b9d3ff", "#2b4a86", "#d9dde3"),
    "png-drayna": ("tiara", "#ffd59a", "#a0522d", "#d9dde3"),
    "png-lyra": ("beer-stein", "#ffd27a", "#8a5a14", "#d9dde3"),
    "png-tafeo": ("harp", "#f5b8e8", "#7a2f6e", "#d9dde3"),
    "png-madre-dello-sposo": ("pearl-necklace", "#e3d7f2", "#5b4a7a", "#d9dde3"),
    "png-tarwin": ("archer", "#b8e08a", "#3d6b1f", "#d9dde3"),
    "png-arla": ("cook", "#fff0d0", "#b07a3a", "#d9dde3"),
    "png-pampo": ("blacksmith", "#f0b090", "#6e2f1a", "#d9dde3"),
    "png-sandals": ("sandal", "#e6d2a8", "#7a5a2a", "#d9dde3"),
}
for name, (icon, light, dark, ring) in T.items():
    svg = (src / f"{icon}.svg").read_text(encoding="utf-8")
    paths = [d for d in re.findall(r'<path[^>]*\sd="([^"]+)"', svg) if d != "M0 0h512v512H0z"]
    assert paths and all(re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz0-9.,\s\-eE]+", d) for d in paths), icon  # solo dati di path
    glyph = "".join(f'<path fill="#fff" d="{d}"/>' for d in paths)
    out.joinpath(f"{name}.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
        f'<defs><radialGradient id="g" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="{light}"/>'
        f'<stop offset="1" stop-color="{dark}"/></radialGradient></defs>'
        '<circle cx="256" cy="256" r="244" fill="url(#g)"/>'
        f'<g transform="translate(256 256) scale(0.62) translate(-256 -256)" filter="drop-shadow(0 6px 6px rgba(0,0,0,.45))">{glyph}</g>'
        f'<circle cx="256" cy="256" r="234" fill="none" stroke="{ring}" stroke-width="20"/>'
        '<circle cx="256" cy="256" r="248" fill="none" stroke="#1b1b1b" stroke-width="8"/></svg>', encoding="utf-8")
    print(name, len(paths), "path")
