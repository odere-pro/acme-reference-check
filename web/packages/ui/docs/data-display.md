---
description: "How odere_ds shows data: the choice of a table, a chart, a tile or a badge, and the rules for colour, numbers and names."
tags: [docs, design]
timestamp: 2026-12-15T13:54:58Z
---

# Data display

**Bottom line:** choose the component from the question that the reader has. Each table has a caption, each chart has a name and a legend, and each state has a label. The build makes each table and each chart, so the data shows with no script.

## Why

The reader must find the main number fast and compare values correctly. The same data must make sense in each mode, on paper and with a screen reader.

## How

### Choose a component

| Question of the reader | Component |
|---|---|
| What are the main numbers? | `StatTiles` |
| What are the values of each row? | `Table`, with the rows in props |
| What are the rows of a large data file, and which rows have one state? | `DataTable` from comma separated values (CSV), with `FilterBar` |
| Do the parts add up to less than the target? | `BarChart` |
| Is each value inside its own target? | `BulletChart` |
| What is the state of one item? | `Badge` |
| How far did the reader or a task go? | `ProgressBar` |

Each component has an `AGENTS.md` file with its props. See [components/AGENTS.md](../components/AGENTS.md).

### Tables

- Give each table a `caption`.
- List the number columns in the `numeric` prop of `Table`. These columns align to the right, so the digits line up.
- The head of `Table` stays at the top when the reader scrolls.
- `DataTable` shows a known cell value as a badge, from the `badges` prop. The `tagColumns` prop gives the tags for `FilterBar`.
- Give the `DataTable` an `id`, and give the same value to the `target` prop of `FilterBar`.
- The first chip of `FilterBar` shows all rows. Give it the value `""`.

### Charts

- `BarChart` and `BulletChart` are inline scalable vector graphics (SVG) that the build makes. The maths is in `behaviours/charts.ts`.
- Give each chart a `title` for a screen reader and a `unit` for its numbers.
- Use the series colours `color.series.1` and the next steps in their order. Do not choose a colour for its meaning.
- `color.done` shows a measured or finished value. `color.on-bar` is the text colour on a bar.
- A target is a dashed line or a dashed mark, so the reader does not need the colour to find it.
- Add a `Legend` when a chart has more than one series. Each key of the legend names one colour.
- Put a chart in a `Figure` to give it a caption.
- The `bar` tokens set the height, the grid and the dot pattern of the bars.

### Badges and states

| Tone of `Badge` | Colour token | Use |
|---|---|---|
| `pass` | `color.pass` | A check passed |
| `fail` | `color.fail` | A check failed |
| `warn` | `color.warn` | A check needs attention |
| `neutral` | `color.neutral` | No state or no data. The default |

- The label always says the state. The colour only adds to the label.
- Use the state colours only for a state. Do not use them for a series of a chart.

### Numbers

- The site formats each value before it gives the value to a component. A component does not round a number.
- Use `percent` from the package for a percent. It rounds half to even.
- Give the unit after each number.
- Show a missing value as a word in the label, for example "No data". Do not show 0 for a missing value.
