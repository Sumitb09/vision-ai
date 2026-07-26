# Architecture

Atlas Vision AI is a FastAPI modular monolith organized by application services.
Routers remain thin and delegate authentication, vision, multimodal, agent, and
computer-use use cases to typed services. PostgreSQL stores durable relational and
vector data; Redis provides cache, short-term memory, rate-limit state, and Celery
broker/result storage. Long-running OCR, vision, embedding, document, and email
jobs run in Celery workers.

The production edge is Nginx. Application instances are stateless and scale
horizontally; models use lazy singleton registries per process. Object storage is
abstracted behind local and S3-compatible adapters.
