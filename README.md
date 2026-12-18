# Insiyan pivot deck

15-slide pitch deck (Turkish) for Insiyan, a social intelligence platform: *Toplumu dinleyin. Geleceği simüle edin.*

**View it:** https://hexcantcode.github.io/insiyan-pivot-deck/

Controls: `←` `→` / click / swipe to move, `N` for speaker notes, `F` for fullscreen. Each slide has its own URL (`#cover`, `#sim-fiyat`, …).

## Layout

- `src/slides/*.html` — one `<section>` per slide, 1920×1080, speaker notes in the trailing `<aside>`
- `src/deck.css` — shared styles
- `src/deck.json` — slide order, sections, fonts
- `src/assets/` — images
- `build.py` — bundles everything into `docs/index.html` (served by GitHub Pages)

## Build

```sh
python3 build.py
```

No dependencies. Edit files in `src/`, rebuild, commit `docs/`.
