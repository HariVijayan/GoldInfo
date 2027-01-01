# Styling and layout

## 1. Files

| File | Holds |
| --- | --- |
| `styles/index.css` | Imports the rest |
| `tokens.css`, `themes/`, `theme-accents.css` | Colours, fonts, spacing variables |
| `base.css`, `layout.css`, `header.css`, `tabs.css`, `footer.css` | Page structure |
| `forms.css`, `controls.css`, `panels.css`, `states.css`, `badges.css`, `notice.css` | Shared pieces |
| `charts.css`, `chart-panels.css`, `chart-parts.css` | Charts |
| `savings.css`, `forecast.css`, `trend.css`, `buying-signal.css` and others | Feature areas |

Change colours in the tokens and themes, not in components.

## 2. Themes and fonts

Light and dark follow the browser until you choose. Headings use Fraunces and body text IBM Plex Sans, both bundled (Latin only). Indian scripts use the fonts on the visitor's device.

## 3. Screen sizes

| Width | Behaviour |
| --- | --- |
| Wide | All header controls in one row |
| Narrow | Header pinned; model, theme and language in a side drawer; sections stack |

Check every new component at about 375 px and 1280 px, in both themes and in a language with long words.
