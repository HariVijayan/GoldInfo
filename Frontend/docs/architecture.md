# Architecture

```
src/
  app/          the page and its providers
  views/        one entry per tab
  components/   common/, layout/, then one folder per feature
  hooks/        run state per feature, shared behaviour
  api/          requests and response checks
  config/       options, labels, defaults
  context/      model choice, retail pricing
  utils/        formatting and chart preparation
  types/        shapes of data
  i18n/ theme/ styles/
```

Inside `api`, `hooks`, `config`, `types` and `utils`, files are grouped by feature.

## How a tab works

`*Controls` collects inputs, a `use*Run` hook runs the request and holds its state, and `*Dashboard` places the sections. One file is one dashboard section.

A tab is created when first opened and then kept, so inputs and results survive switching tabs. Each tab has its own error boundary.
