# Accessible Smithsonian

An accessible, keyboard-first Smithsonian 3D collection explorer built around the Smithsonian
[Voyager Explorer](https://smithsonian.github.io/dpo-voyager/explorer/usage/) web component and
Smithsonian Open Access content.

The custom interface intentionally exposes only the first Voyager tour for each model. Voyager's
native interface is hidden; object selection and tour controls are provided by the accessible shell.

The checked-in [model catalogue](models.json) contains Smithsonian Open Access Voyager
packages with native tour, article, annotation, or Wikipedia overview content. Model geometry and
imagery are streamed one object at a time. Wikipedia fallbacks are limited to the first summary
paragraph and include their source URL in the generated metadata.

## Run without Node

```bash
python serve.py
```

Open `http://127.0.0.1:5173/`. The app is compiled static HTML, CSS, JavaScript, and model metadata.
Object ordering remains randomized in browser JavaScript. Python is used only as a local preview
proxy for Smithsonian assets and is not required by a static production host.
