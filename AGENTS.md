# Repository map

- `jobfeed/feed.py` is the implementation module. Use `load()` and `fresher_feed(jobs)` as the Python entry points. `jobfeed/__init__.py` is empty. The starter has no CLI or HTTP server.
- `load()` reads `data/jobs.json` relative to the working directory. The fixture contains 325 fictional posts with `id`, `title`, `company`, `city`, `experience`, `posted_on`, and `url`.
- `fresher_feed()` deduplicates by company, title, and city, retaining the first occurrence. It then filters with `is_fresher()`, which calls `min_years()` and accepts parsed values of zero or one. It returns copies with cities processed by `normalize_city()`, in retained input order.
- `tests/test_feed.py` covers city aliases, experience parsing, and deduplication. See `ISSUE.md` for the task and local diagnosis. No separate assessment brief was found in the starter or its ZIP archive.

## Verified commands

Run from the repository root. Exercise the feed through its Python entry points:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -c 'from jobfeed.feed import load, fresher_feed; jobs = load(); print(f"{len(jobs)} source jobs, {len(fresher_feed(jobs))} feed jobs")'
```

Run the existing suite with pytest already installed:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider
```

The module invocation makes the repository importable in this environment. The README's install command stops at the externally managed Python restriction here.
