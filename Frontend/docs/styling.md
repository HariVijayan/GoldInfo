# Styling and layout

Plain CSS in `src/styles/`, imported by `index.css`. `tokens.css` and `themes/` hold colours, so change a colour there and not in components.

Light and dark themes follow the browser until the user chooses (`theme/theme.ts`).

On small screens the header is pinned and model, theme and language move into a side drawer. Check new components at phone and desktop widths.
