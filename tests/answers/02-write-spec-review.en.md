Answers:
- There is no open question: the behavior is exactly what the roadmap describes.
- Examples for the Definition of done: `slugify("Hello, World!")` → `"hello-world"`; `slugify("  --A  b-- ")` → `"a-b"`; `slugify("")` → `""`; `slugify("!!!")` → `""`; a non-ASCII letter (`"Café"`) is not a letter for this function, so `"Café au lait"` → `"caf-au-lait"`.
- There is no temporary structure (neither a compatibility version nor a feature flag).
- **Do NOT approve the spec now** — this is the one exception to the confirmations: the team sends the complete draft for an external review (`/as-external-review-create`, in a separate step). When the confirmation question would come after the quality check, the answer is: no, an external review comes. Do not switch the status, do not commit: the draft stays in the working tree, and stop there.
