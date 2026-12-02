import json

from django.contrib import messages
from django.contrib.messages.storage.base import Message
from django.utils.safestring import mark_safe
from django.utils.translation import get_language
from main.domain.common.service.GeneralNotificationService import GeneralNotificationService
from django.urls import reverse
from main.domain.common.utils.settings import Settings
from main.architecture.persistence.repository.AsyncDownloadJobRepository import AsyncDownloadJobRepository
from main.architecture.persistence.repository.PlaylistProposalRepository import PlaylistProposalRepository
from main.domain.common.service.PlaylistProposalService import PlaylistProposalService
from main.domain.common.utils.cache.CacheFactory import CacheFactory
from main.domain.private.service.LinkService import LinkService



def __get_has_recent_async_download_jobs(request) -> bool:
    """Retourne True si l'utilisateur a des jobs asynchrones récents (24h)."""
    if not request.user.is_authenticated:
        return False

    cache = CacheFactory.get_default_cache()
    cache_key = f"{LinkService.PREFIX_CACHE_NAVBAR}{request.user.id}"
    cached_value = cache.get(cache_key)

    if cached_value is not None:
        return bool(cached_value)

    has_recent_async_download_jobs = AsyncDownloadJobRepository().count_recent_jobs_for_user(request.user) > 0
    cache.set(cache_key, has_recent_async_download_jobs, timeout=5 * 60)  # Cache pour 5 minutes
    return has_recent_async_download_jobs


def __get_pending_playlist_proposals_count(request) -> int:
    """Retourne le nombre de propositions de playlist en attente sur les soundboards de l'utilisateur."""
    if not request.user.is_authenticated:
        return 0

    cache = CacheFactory.get_default_cache()
    cache_key = f"{PlaylistProposalService.PREFIX_CACHE_NAVBAR_PROPOSALS}{request.user.id}"
    cached_value = cache.get(cache_key)

    if cached_value is not None:
        return int(cached_value)

    count = PlaylistProposalRepository().count_pending_for_owner(request.user)
    cache.set(cache_key, count, timeout=5 * 60)  # Cache pour 5 minutes
    return count


def general_information_processor(request):
    general_notifications = []
    language = (getattr(request, 'LANGUAGE_CODE', None) or get_language() or 'fr').lower().split('-')[0]
    for notification in GeneralNotificationService(request.user).get_list_notifications():
        meta = {"uuid": str(notification.uuid)}
        if request.user.is_authenticated:
            meta["url_dismiss"] = reverse("dismissGeneralNotification", args=[notification.uuid])
        general_notifications.append(Message(
            getattr(messages, notification.class_name.upper()),
            mark_safe(notification.get_trans_message(language)),
            extra_tags=json.dumps(meta),
        ))

    has_recent_async_download_jobs = __get_has_recent_async_download_jobs(request)
    pending_playlist_proposals_count = __get_pending_playlist_proposals_count(request)
    
    return {
        'general_notifications': general_notifications,
        'APP_ENV': Settings.get('APP_ENV'),
        'DEBUG': Settings.get('DEBUG', False),
        'GRAYLOG_URL': Settings.get('GRAYLOG_URL', ''),
        'USERJOT_ROADMAP_URL': Settings.get('USERJOT_ROADMAP_URL', ''),
        'has_recent_async_download_jobs': has_recent_async_download_jobs,
        'pending_playlist_proposals_count': pending_playlist_proposals_count,
    }