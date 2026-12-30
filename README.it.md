[English](README.md) · **Italiano**

# Modelli per Civitas

Un catalogo aperto di edifici per **Civitas**, mod per Minecraft (Forge 1.20.1). Nel pannello web della mod, pagina *Modelli*, compaiono sotto *Catalogo*: si guardano in 3D, si insegnano a un villaggio o si fanno costruire in un punto. I file `.nbt` funzionano anche con i blocchi struttura del gioco base.

![](previews/in-game.jpg)

| | | |
|---|---|---|
| ![](previews/miners-cottage.png)<br>Casa del minatore | ![](previews/smithy.png)<br>Fucina con forgia aperta | ![](previews/dovecote.png)<br>Colombaia |
| ![](previews/greenhouse.png)<br>Serra | ![](previews/wash-house.png)<br>Lavatoio | ![](previews/garden-pavilion.png)<br>Padiglione da giardino |

## Aggiungere un modello

1. Metti il file (`.nbt`, `.schem` o `.litematic`, al massimo 5 MB) in `models/`.
2. Aggiungi una voce in `index.json`: `name`, `author`, `licence`, `file`; `mods` elenca le mod che servono.
3. Apri una pull request. Solo **opere tue**, o con una licenza che permette di ridistribuirle: scrivi quale.

La mod toglie i blocchi comando e il contenuto dei contenitori quando carica un modello.

## Licenza

I nostri modelli sono [CC0](LICENSE): usali come vuoi. Li produce `tools/make.py`. Gli altri hanno la licenza scritta in `index.json`.
