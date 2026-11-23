# Design of the panel

How the store looks and why. Short on purpose: the rules a change has to keep, and the bar a run of `design-audit` holds it to.

## Who it is for, and how it should feel

One person running their own server, often from a phone on the tailnet, often to fix something. The panel is **calm and plain**: white or
dark, one accent, thin lines, room to breathe. Nothing decorative that carries no information (the cards with a big number and a small chart
stay because they are the numbers). It says what is happening in words a person would use, and asks twice only for what cannot be undone.

## Principles

1. **One look from one place.** Colours, sizes, spacing, radii, shadows, layers and motion come from the tokens in `store/style.css` (`:root`). A value
   outside the scale needs a reason.
2. **Readable first.** Text never goes under 12 px. Every text and background pair reaches 4.5:1 (3:1 for large text and for the parts of a control), in both themes.
3. **Reachable.** A target is at least 24 px (a button 32 px where it can be); everything works by keyboard with a visible focus ring; every control has a name a
   screen reader can say; hover is only for a pointer that can hover.
4. **Honest about waiting and about nothing.** A wait with no data yet shows grey bars (a skeleton), not a line of words. An empty place says what goes there and
   what to do. What can be taken back (stopping an app) offers **Undo**; what cannot (deleting data) asks for the name.
5. **Quiet motion.** Short (120 to 400 ms), ease-out, only what helps; a person who asks for less gets none (`prefers-reduced-motion`).
6. **One icon set.** Strokes of 24 px drawn as a mask (`.i .i-name`), never emoji; they take the text colour.
7. **Straight.** No rounded corners: 1 px lines, rectangles for buttons, chips, fields, cards and icon plates; the active place is marked by a 3 px accent bar; button and
   chip labels are small capitals with a little tracking. A corner is given back in one place (the radius tokens), not per rule.
8. **Works at every width.** A phone gets cards where a table was; a tablet gets its own band (721 to 1024 px); nothing scrolls sideways except what is meant to.

## The tokens

| | |
| --- | --- |
| Type | `--fs-xs` 12, `--fs-sm` 13, `--fs-base` 15, `--fs-lg` 17, `--fs-xl` 22, `--fs-2xl` 35 px (root is 15 px) |
| Space | `--s-1` 4, `--s-2` 8, `--s-3` 12, `--s-4` 16, `--s-5` 24, `--s-6` 32, `--s-7` 48, `--s-8` 64 px |
| Radii | all **0** (`--r-sm --r-md --r-lg --r-pill --r-ico`, `--radius`, `--radius-sm`): the straight style. Only status dots and spinners stay round (`50%`) |
| Elevation | `--sh-1`, `--sh-2` (menus), `--sh-3` (dialogs); a line is `inset 0 0 0 1px var(--line)`, not a shadow |
| Layers | `--z-base` 1, `--z-raised` 3, `--z-above` 5, `--z-sticky` 8, `--z-dropdown` 20, `--z-overlay` 40, `--z-toast` 100 |
| Motion | `--dur-1` 120, `--dur-2` 200, `--dur-3` 400 ms; `--ease` ease-out-quart |
| Colour | `--bg --card --card-2 --fg --muted --line --accent --accent-soft --ok --warn --bad`, light and dark; `--muted` is 4.5:1 on every surface |

## The bar, and how it is checked

`node store/test/browser.js <url> <token-file> <dir> design-audit` opens every page in both themes (read only) and counts, from the computed styles,
the text pairs under 4.5:1 (3:1 large), text under 12 px, targets under 24 px (a checkbox or radio inside its label counts as the label), and controls
without a name. **A count above zero fails the run** (exit code 1). When it fails, fix the cause (a token, a rule), not the audit.

What it does not see: meaning (is the copy clear?), order of focus, a screen reader's reading, and states that need a click to appear. Those are
looked at by hand when a page is added.

## Covers, the Petrol theme and the Store

My apps shows each app as a square cover: the icon on its own colour, the name under it (like Plex), nothing laid over the picture. A stopped app is gray. Resting the pointer on a cover for a second grows it with a glass sheen and opens a translucent card beside it (state, use, version, category, Open/Stop/customize). The title of the list is a category selector with a sort control (alphabetical, state, last used, CPU, memory, updates first); the recently used apps are a scrolling row. State and updates live in the bell at the top right, not on the covers. Every icon's drawing is measured and scaled to the same share of its plate on every screen; a tile icon (a coloured rounded square) fills the cover in its own colour, and a colour chosen in Customize replaces the whole background.

The **Petrol** theme (Settings → Appearance) is a flat slate blue with the teal accent. The Store is a list of square covers (1, 2 or 3 per row), each with a same-size Install / Installed / Unavailable button at the bottom right, a "···" menu, up to three labels, and, after a second, a card with the first screenshot. A row of the newest apps, a filter (all, installed, not installed) and the same sort control sit above it.

## The custom install sheet

One screen in sections (Required when the app needs a secret or a value, General, Access, Data, Resources, Advanced). A dot on a tab means something in it changed (accent) or is wrong (red); a bar under the tabs names what changed in that section, each with a button that puts it back; the footer counts the changes and has "Restore all". The server's own check runs a moment after the last change and its errors show at the top of the section they belong to. Install waits for the required fields; Ctrl+Enter installs. An app with helper containers shows them as chips ("App", "Database · postgres", "Cache · redis"…) above the sections, each with a dot when something in it changed or is wrong; changing the major version of a database, cache, queue or search index, or publishing its port, shows a warning; the footer counts the changes per container and can restore the open container or all of them. **Export** saves the sheet's choices (image and version, ports, volumes, variables, devices, groups, limits, restart, permissions, network, look) as a `.json`, never the passwords typed under Required; **Import** fills the sheet from such a file (of the same app; what does not fit is said), and the checks run as on any change.

## What this panel does not do

No emoji as icons, no gradient text, no glass as decoration, no bounce or elastic motion, no neon accents, no modal for what a line of text can say. Dialogs
are the native `<dialog>`.
