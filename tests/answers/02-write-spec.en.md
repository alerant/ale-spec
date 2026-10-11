Answers:
- There are no open questions: the behaviour is exactly what the roadmap describes.
- Examples for the Definition of done: `slugify("Hello, World!")` → `"hello-world"`; `slugify("  --A  b-- ")` → `"a-b"`; `slugify("")` → `""`; `slugify("!!!")` → `""`; a non-ASCII letter (`"Café"`) is not a letter for this function, so `"Café au lait"` → `"caf-au-lait"`.
- No temporary structure (no compatibility version, no feature flag).
- Approve the spec as written.
