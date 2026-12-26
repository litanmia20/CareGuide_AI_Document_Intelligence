# AI Prompts and AI-Assisted Development Disclosure

## Extraction prompt
The application prompt in `app/ai_extractor.py` instructs an LLM to extract invoice information from document text and return JSON only. The expected information includes invoice number/date, supplier/customer, subtotal, tax, total, currency, and line items. Missing or uncertain values should remain null rather than being invented. The exact current prompt is maintained in `app/ai_extractor.py`.

## AI-assisted development disclosure
AI tools were used as development assistance for planning, code drafting, debugging, documentation, and test/workflow guidance. The candidate executed the implementation locally, tested the backend, connected the frontend, and published the source repository. The candidate remains responsible for the code, technical decisions, testing, and disclosed limitations.

## Runtime limitation
The final live LLM extraction attempt was blocked by the API provider's HTTP 429 response indicating no remaining API credits. No successful final live extraction or accuracy benchmark is claimed.
