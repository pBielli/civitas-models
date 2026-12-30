**English** · [Italiano](README.it.md)

# Civitas models

An open catalogue of buildings for the **Civitas** Minecraft mod (Forge 1.20.1). In the mod's web panel, page *Models*, they appear under *Catalogue*: look at one in 3D, teach it to a village, or have it built on a spot. The `.nbt` files also work with vanilla structure blocks.

![](previews/in-game.jpg)

| | | |
|---|---|---|
| ![](previews/miners-cottage.png)<br>Miner's cottage | ![](previews/smithy.png)<br>Smithy with an open forge | ![](previews/dovecote.png)<br>Dovecote |
| ![](previews/greenhouse.png)<br>Greenhouse | ![](previews/wash-house.png)<br>Wash house | ![](previews/garden-pavilion.png)<br>Garden pavilion |

## Adding a model

1. Put the file (`.nbt`, `.schem` or `.litematic`, at most 5 MB) in `models/`.
2. Add an entry to `index.json`: `name`, `author`, `licence`, `file`; `mods` lists the mods it needs.
3. Open a pull request. Only **your own work**, or work whose licence allows it to be passed on: say which.

Command blocks and other people's items inside containers are removed by the mod when a model is loaded.

## Licence

Our own models are [CC0](LICENSE): do as you like with them. They are made by `tools/make.py`. Others carry the licence named in `index.json`.
