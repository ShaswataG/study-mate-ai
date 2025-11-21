from app.services.document_processing_service import DocumentProcessingService
from app.services.video_processing_service import VideoProcessingService
from app.services.youtube_processing_service import YouTubeProcessingService

class ContentProcessingServiceFactory:
    @staticmethod
    def get_service(content_type: str, session):
        mapping = {
            "document": DocumentProcessingService,
            "video": VideoProcessingService,
            "youtube": YouTubeProcessingService
        }
        service_cls = mapping.get(content_type)
        if not service_cls:
            raise ValueError(f"Unsupported content type: {content_type}")
        return service_cls(session)
