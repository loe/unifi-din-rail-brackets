# DIN rail brackets for UniFi USW-Flex and Flex Mini 2.5G

One 35 mm (TS35) DIN rail clip, used two ways:

| Switch | Print | Also needed |
|---|---|---|
| USW-Flex | `din-clip` | The wall mount plate that came with the switch |
| Flex Mini 2.5G (USW-Flex-2.5G-5) | `din-clip` + `flex-mini-2.5g-cradle` | Nothing else |

Screws and nuts: see [HARDWARE.md](HARDWARE.md). The screws supplied with the
USW-Flex won't work here; they are too long.

![Assembly](out/preview.png)

## Print

Material: PETG or ASA. Avoid PLA: the latch is a spring, and the switches run warm.

| File | Orientation | Supports |
|---|---|---|
| `out/din-clip-fit-test.stl` | As exported, on its side | None |
| `out/din-clip.stl` | As exported, on its side | None |
| `out/flex-mini-2.5g-cradle.stl` | As exported, flat on its back | None |

0.2 mm layers, 4 walls, 25% infill. Keep the clip on its side, otherwise the
latch spring will snap along the layers.

One USW-Flex and two Flex Mini 2.5Gs fit on one plate: 3 clips and 2 cradles
in PETG Basic on a Bambu Lab H2D with a Textured PEI plate, using the settings
above. That takes about 5 h 50 min and 192 g.

**Print the fit test first.** It is a 12 mm slice of the clip. It should hook on,
click, and come off when you pull the tab.

## Assemble

1. Push an M4 nut into each hex pocket in the back of the clip.
2. Screw the USW-Flex wall plate (arrow up) or the cradle to the front of the clip.
   The screw heads must sit flush.
3. Hook the top of the clip over the rail, then press the bottom until it clicks.
4. USW-Flex: press it over the plate and slide it down until it locks.
   Flex Mini 2.5G: press it straight in, ports down, until both side arms click.

To remove it from the rail, pull the tab below the switch towards you and lift the
bottom edge away.

## Adjust

Change the values at the top of `brackets.py`, then run:

```bash
uv run brackets.py
```

| Problem | Change |
|---|---|
| Rail slot too tight, or a heavy 35x15 rail with a 1.5 mm lip | Raise `RAIL_T` |
| Clip rattles on the rail | Lower `RAIL_T` by 0.1 to 0.2 |
| Latch too stiff or too loose | Lower or raise `SPRING_T` by 0.2 |
| Flex Mini too tight or too loose in the cradle | Raise or lower `FIT` by 0.1 |

## Where the dimensions come from

- USW-Flex hole spacing (40 mm): Ubiquiti's Quick Start Guide, confirmed by
  measuring the real plate.
- Switch body shapes: the 3D models on Ubiquiti's store pages. The listed 122.5 mm
  for the USW-Flex includes the port cover; the body is about 107 x 98 mm.
- USW-Flex wall plate size and thickness are estimated from drawings. The clip
  only depends on its two holes.
- The Flex Mini's reset pinhole is on its underside, so unclip the switch from the
  cradle to reach it.
