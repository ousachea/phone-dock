# Phone dock

A 3D-printable charging dock for four phones, with hidden cables. It's designed for a wood desk, printed in matte black, and modelled in [Forma](https://www.npmjs.com/package/forma-3d).

The phones it's sized for, front to back:

| Row | Phone | Size (mm) |
|---|---|---|
| 1 | iPhone 16 Pro Max | 163 × 77.6 × 8.25 |
| 2 | Redmi Turbo 4 Pro | 163.1 × 77.9 × 8.0 |
| 3 | Galaxy Note 10 | 151 × 71.8 × 7.9 |
| 4 | Pixel XL | 154.7 × 75.7 × 8.5 |

There are two current designs. Both fit a 256 mm print bed.

## v11: upright, plug-in base

| With phones | Empty |
|---|---|
| ![v11 with phones](phone_dock_v11_detail_grey.png) | ![v11 empty](phone_dock_v11_empty_grey.png) |

The phones stand portrait, port down, leaning back 12°. Each USB-C plug is fixed in a sleeve under its pocket floor, so you drop the phone straight onto it. All four cables run in a channel underneath and leave through one hole at the back.

- **Size:** 87 × 97 × 122 mm; with phones in, about 234 mm tall.
- **Print:** `phone_dock_v11_upright.3mf`. The channel ceilings are flat bridges, so turn on bridging or tree supports.
- **Setup:** flip the dock over, push each plug up into its sleeve from underneath, then lay the cables in the channel.

## v10: compact block with a cable cap

| With phones | Cap off | Back |
|---|---|---|
| ![v10 with phones](phone_dock_v10_detail_grey.png) | ![v10 cap off](phone_dock_v10_open_grey.png) | ![v10 back](phone_dock_v10_back_grey.png) |

The phones lie on their long edge in a stepped block, each row 16 mm higher. The plugs drop into a hollow side panel, and a removable cap closes it.

- **Size:** 164 × 78 × 109 mm, plus 5 mm for the cap.
- **Print:** `phone_dock_v10.3mf` and `phone_dock_v10_cap.3mf`. Print the cap lying on its flat outer side, which needs no supports.

## Before you print

- **Measure your plugs.** Both designs assume a straight USB-C plug body of about 12 × 6.5 × 20 mm. In v11, set your sizes in `pw`, `pt` and `pl` at the top of the `.forma` file.
- **Phone cases:** the pockets fit bare phones with 0.4 mm of play per side. For cases, raise `c` by twice the case thickness.
- **Camera bumps:** the dividers behind the iPhone, Redmi and Note 10 are 5, 4 and 3 mm thick, so each camera bump clears the screen behind it.
- **Stability:** use at least 15% infill, and stick 10 mm rubber feet in the four recesses underneath.

The renders here are grey so the detail shows; the model colour is matte black. For an interactive 3D view, open `preview.html` (currently v11).

## Rebuild from source

```bash
npx -y forma-3d eval --strict --unit mm --out phone_dock_v11_upright.3mf phone_dock_v11_upright.forma
npx -y forma-3d eval --strict --unit mm --scene --render preview.png --view iso phone_dock_v11_upright.forma
```

Without `--scene`, only the dock is exported. With it, the phones, cables and desk are included for previews.

## Earlier versions

| v5 | v6 | v8 | v9 |
|---|---|---|---|
| ![v5](phone_dock_v5_iso.png) | ![v6](phone_dock_v6_iso.png) | ![v8](phone_dock_v8_iso.png) | ![v9](phone_dock_v9_detail_grey.png) |

- **v3–v5:** the stepped sideways dock, with an anti-tip ballast tray. v5 added the scalloped front edge.
- **v6:** an open cable channel on the left side, and braces behind the tallest divider.
- **v8:** redesigned as a solid matte-black block with a taller side panel hiding the plugs.
- **v9:** phones reordered to iPhone, Redmi, Note 10, Pixel.
- **v10:** removable cable cap and an arched rear cable hole.
