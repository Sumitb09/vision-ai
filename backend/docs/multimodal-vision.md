# Multimodal Vision AI

The multimodal pipeline validates and normalizes uploads, checks Redis using a
SHA-256 content key, then calls the provider selected by `VISION_PROVIDER`.
Providers implement one `VisionProvider` contract: `gpt-4.1-vision`,
`gemini-2.5-flash`, and `qwen2.5-vl`. Provider-specific SDK imports are lazy.

`POST /api/v1/multimodal/image`, `/screenshot`, `/chart`, and `/ocr` accept a
multipart `file` plus a bearer token. Image and screenshot requests return the
shared response envelope with request id, elapsed seconds, provider, token usage,
confidence, and structured output. `/ocr` uses PaddleOCR and returns lines,
paragraphs, headings, numbers, and table-like rows.

`POST /api/v1/multimodal/document` accepts PDF, DOCX, PPTX, PNG, or JPEG and
returns `202` with a request id. Poll `GET /api/v1/multimodal/document/{request_id}`
for the result or cancel queued work with `DELETE` on the same path. PDFs are
rasterized with PyMuPDF; DOCX and PPTX native text is rendered as a preview for
the vision provider. Document output includes deterministic lexical embeddings for
indexing fallback.

Redis entries are namespaced by operation and SHA-256 payload hash. Cached results
use `CACHE_TTL`; unavailable Redis logs a warning and never prevents analysis.
