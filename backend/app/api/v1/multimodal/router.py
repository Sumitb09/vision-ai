"""Authenticated HTTP endpoints for multimodal Vision AI analysis."""

from typing import Annotated
from uuid import uuid4

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from loguru import logger

from app.services.auth.jwt import CurrentUser
from app.services.multimodal.response import MultimodalResponse
from app.services.multimodal.service import MultimodalService, document_jobs

router = APIRouter(prefix="/multimodal", tags=["Multimodal Vision AI"])


def get_multimodal_service() -> MultimodalService:
    """Build the request service with the configured provider dependencies."""
    return MultimodalService()


ServiceDependency = Annotated[MultimodalService, Depends(get_multimodal_service)]


async def _read_image(upload: UploadFile) -> bytes:
    """Read an uploaded file and reject an empty body."""
    payload = await upload.read()
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty."
        )
    return payload


def _failure(exc: Exception) -> HTTPException:
    logger.exception("Multimodal request failed")
    return HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))


@router.post("/image", response_model=MultimodalResponse)
async def analyze_image(
    file: Annotated[UploadFile, File(...)], service: ServiceDependency, _: CurrentUser
) -> MultimodalResponse:
    """Understand an uploaded image."""
    try:
        return service.analyze_image(await _read_image(file))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    except Exception as exc:
        raise _failure(exc) from exc


@router.post("/screenshot", response_model=MultimodalResponse)
async def analyze_screenshot(
    file: Annotated[UploadFile, File(...)], service: ServiceDependency, _: CurrentUser
) -> MultimodalResponse:
    """Explain an uploaded desktop or application screenshot."""
    try:
        return service.analyze_screenshot(await _read_image(file))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    except Exception as exc:
        raise _failure(exc) from exc


@router.post("/chart", response_model=MultimodalResponse)
async def analyze_chart(
    file: Annotated[UploadFile, File(...)], service: ServiceDependency, _: CurrentUser
) -> MultimodalResponse:
    """Explain a chart or graph."""
    try:
        return service.analyze_chart(await _read_image(file))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    except Exception as exc:
        raise _failure(exc) from exc


@router.post("/ocr", response_model=MultimodalResponse)
async def extract_ocr(
    file: Annotated[UploadFile, File(...)], service: ServiceDependency, _: CurrentUser
) -> MultimodalResponse:
    """Run PaddleOCR extraction on an uploaded image."""
    try:
        return service.extract_ocr(await _read_image(file))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    except Exception as exc:
        raise _failure(exc) from exc


@router.post(
    "/document", response_model=MultimodalResponse, status_code=status.HTTP_202_ACCEPTED
)
async def analyze_document(
    file: Annotated[UploadFile, File(...)],
    background_tasks: BackgroundTasks,
    service: ServiceDependency,
    _: CurrentUser,
) -> MultimodalResponse:
    """Queue long-running PDF, DOCX, PPTX, or image document analysis."""
    payload, request_id = await _read_image(file), str(uuid4())
    filename = file.filename or "document"
    background_tasks.add_task(
        document_jobs.run,
        request_id,
        lambda: service.analyze_document(payload, filename),
    )
    return MultimodalResponse(
        request_id=request_id,
        processing_time=0.0,
        provider=service.provider_name,
        tokens_used=0,
        confidence=0.0,
        structured_output={"filename": filename},
        status="queued",
    )


@router.get("/document/{request_id}", response_model=MultimodalResponse)
async def document_result(request_id: str, _: CurrentUser) -> MultimodalResponse:
    """Fetch a completed background document result."""
    result = document_jobs.result(request_id)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document result is not available yet.",
        )
    return result


@router.delete("/document/{request_id}", status_code=status.HTTP_202_ACCEPTED)
async def cancel_document(request_id: str, _: CurrentUser) -> dict[str, str]:
    """Cancel a queued document analysis request."""
    document_jobs.cancel(request_id)
    return {"request_id": request_id, "status": "cancelled"}
