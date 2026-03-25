## What

Adds a search form to the rooms panel (`/rooms/`) that filters the list by room name using a case-insensitive substring match.

## Why GET and not POST/AJAX

A GET form is the idiomatic choice for a read-only filter:
- The search term lives in the URL (`?name=Room+1`), making results shareable and bookmarkable
- No CSRF token needed
- Simpler to test and reason about
- No JS dependency — works without JavaScript

## Changes

**`pms/views.py` — `RoomsView.get()`**
- Reads the `name` query param and strips surrounding whitespace
- Applies `filter(name__icontains=...)` only when a search term is present
- Returns results sorted alphabetically by name (consistent, predictable order)
- Passes `name_filter` back to the context so the input stays filled after submit

**`pms/templates/rooms.html`**
- Search form above the room list (GET, same URL)
- "Limpiar" button appears only when a filter is active
- Empty-state alert when no rooms match the search term

**`pms/tests.py`**
- 7 tests covering: no filter, exact match count, case insensitivity, whitespace stripping, no match, alphabetical ordering, context value preserved
- Uses `@override_settings(STATICFILES_STORAGE=...)` so tests run without requiring `collectstatic` — no environment variables or settings changes needed

## Testing

```bash
docker compose run --rm testservice python manage.py test pms --verbosity=2
```

All 7 tests pass.
