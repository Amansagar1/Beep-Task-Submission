# Notes

What broke:
- `normalize_city` missed capitalized aliases like "Bangalore" because the lookup wasn't lowercased.
- `min_years` used `nums[-1]` instead of `nums[0]`, so "0-2 yrs" returned 2 and excluded freshers.
- `dedupe` checked exact case and kept duplicate URLs that only differed by `utm_` params.

What changed:
- Fixed those three functions in `jobfeed/feed.py` and added `search()` sorted newest first.
- Added `server.py` for `GET /jobs` and `index.html` for a simple mobile-friendly feed with city + search filters.
- Skipped adding frameworks (FastAPI/React) to keep everything zero-dependency. Not deployed live yet.
