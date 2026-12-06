# rustgis (Vibeclones mirror)

Hosted copies of the browser (WebAssembly) builds of [RustGIS](https://github.com/opengeos/RustGIS), a free and open-source GIS in pure Rust, by Open Geospatial Solutions. This repo only mirrors upstream release zips; the code is theirs.

- Latest: `/rustgis/latest/`
- Specific version: `/rustgis/v<version>/`
- Version list: `/rustgis/versions.json`

Each version folder is the unmodified contents of upstream's `RustGIS-<version>-web.zip` release asset, including its license files. One exception: GitHub refuses files over 100 MB, so where a program file is over 95 MB, `scripts/shrink.py` stores it compressed (`.wasm.gz`), adds a short script to `index.html` that unpacks it as the app loads, and updates the offline file list in `sw.js`. Upstream license: Apache-2.0. A scheduled workflow mirrors new releases.

The first four releases (0.1.0 to 0.4.0) have no browser build to host; `skipped.json` says so.
