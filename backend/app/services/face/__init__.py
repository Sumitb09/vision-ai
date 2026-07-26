"""Face-processing service exports."""

from app.services.face.service import FaceService

face_service = FaceService()
__all__ = ["FaceService", "face_service"]
