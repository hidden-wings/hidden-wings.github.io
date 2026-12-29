# HiddenWings V0.1

An independent archive for null results, unsuccessful replications and methodological failures. **Submissions are closed.** The public archive is empty. The separate [demo](https://hidden-wings.github.io/demo/) uses fictional, unreviewed examples and illustrative dates. No upload service is provided.

[中文](https://hidden-wings.github.io/) · [English](https://hidden-wings.github.io/en/)

## Build

Use Python 3.9+ with Git. From this repository, run:

```sh
python tools/build.py --remote --release
python -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8765/ and /demo/. To work offline, place each locked Git source alongside this checkout as records-001, etc., and omit --remote. A build without --release is a **local fixture** with the demo at its root. Never deploy a local fixture. The public workflow only deploys dist, with a separate manifest for each catalog.

No software license is granted here. The CC BY 4.0 notice applies only to individually labeled reports and supplements. The code, brand and interface are outside that grant.
