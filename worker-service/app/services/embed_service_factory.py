# worker-service/app/services/embed_service_factory.py

from app.services.document_embed_service import DocumentEmbedService
from app.services.video_embed_service import VideoEmbedService
from app.services.youtube_embed_service import YouTubeEmbedService

class EmbedServiceFactory:
    @staticmethod
    def get_service(content_type: str, session):
        mapping = {
            "document": DocumentEmbedService,
            "video": VideoEmbedService,
            "youtube": YouTubeEmbedService,
        }
        service_cls = mapping.get(content_type)
        if service_cls is None:
            raise ValueError(f"Unsupported content type: {content_type}")
        return service_cls(session)
