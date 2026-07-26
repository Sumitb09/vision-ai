"""Long-running OCR, vision, embedding, document, and email worker tasks."""

import base64
from typing import Any

from app.workers.celery_app import celery_app


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def ocr_task(self, image_base64: str) -> dict[str, Any]:
    """Run existing PaddleOCR analysis asynchronously."""
    from app.services.multimodal.service import MultimodalService

    self.update_state(state="PROGRESS", meta={"progress": 25})
    result = MultimodalService().extract_ocr(base64.b64decode(image_base64))
    return result.model_dump(mode="json")


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def vision_task(self, image_base64: str) -> dict[str, Any]:
    """Run existing Vision Language Model image analysis asynchronously."""
    from app.services.multimodal.service import MultimodalService

    self.update_state(state="PROGRESS", meta={"progress": 25})
    result = MultimodalService().analyze_image(base64.b64decode(image_base64))
    return result.model_dump(mode="json")


@celery_app.task(bind=True)
def embedding_task(self, text: str) -> list[float]:
    """Generate the existing deterministic document embedding fallback."""
    from app.services.multimodal.service import MultimodalService

    return MultimodalService._text_embedding(text)


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def document_task(self, content_base64: str, filename: str) -> dict[str, Any]:
    """Run document extraction and VLM analysis asynchronously."""
    from app.services.multimodal.service import MultimodalService

    self.update_state(state="PROGRESS", meta={"progress": 10})
    result = MultimodalService().analyze_document(
        base64.b64decode(content_base64), filename
    )
    return result.model_dump(mode="json")


@celery_app.task(bind=True)
def email_task(self, recipient: str, subject: str, body: str) -> dict[str, str]:
    """Delegate email delivery to a configured worker integration."""
    raise RuntimeError("No production email transport is configured.")


def cancel_task(task_id: str) -> None:
    """Revoke a queued or running task by id."""
    celery_app.control.revoke(task_id, terminate=True)
