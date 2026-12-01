
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.urls import reverse

from main.architecture.persistence.models.SharedSoundboard import SharedSoundboard
from main.architecture.persistence.models.SoundBoard import SoundBoard
from main.domain.common.utils.logger import logger
from main.domain.common.utils.cache.CacheFactory import CacheFactory
from main.architecture.persistence.repository.SoundBoardRepository import SoundBoardRepository
from main.architecture.persistence.repository.PlaylistRepository import PlaylistRepository
from main.architecture.persistence.repository.SharedSoundboardRepository import SharedSoundboardRepository

class SharedSoundboardService():
    
    def __init__(self, request, soundboard_uuid):
        self.token = request.COOKIES.get('WebSocketToken')
        self.playback_id = request.GET.get('i')
        self.soundboard_uuid = soundboard_uuid
        self.group_name = f"soundboard_{soundboard_uuid}_{self.token}"
        self.cache = CacheFactory.get_default_cache()
        self.soundboard_repository = SoundBoardRepository()
        self.playlist_repository = PlaylistRepository()


    def music_start(self, playlist_uuid, music):
        
        if(self._get_shared_soundboard()):
            self._diffuser_message(
                {
                    "type": "music_start",
                    "track": music.id,
                    'url_music': reverse('sharedStreamMusic', args=[self.soundboard_uuid, self.token, playlist_uuid, music.id]),
                    "playlist_uuid": str(playlist_uuid),
                    'playback_id': self.playback_id,
                }
            )

    def proposal_music_start(self, proposal_uuid, playlist_uuid, music):
        """Diffuse le démarrage de la piste d'une proposition en attente aux auditeurs de la session partagée."""
        if(self._get_shared_soundboard()):
            self._diffuser_message(
                {
                    "type": "music_start",
                    "track": music.id,
                    'url_music': reverse('sharedProposalStreamMusic', args=[self.soundboard_uuid, self.token, proposal_uuid, music.id]),
                    "playlist_uuid": str(playlist_uuid),
                    'playback_id': self.playback_id,
                }
            )
            
    def reset_soundboard_player(self):
        if(self._get_shared_soundboard()):
            self._diffuser_message(
                {
                    "type": "music_stop_all",
                    "track": None,
                    "playlist_uuid": None,
                }
            )
            
            self._diffuser_message(
                {
                    "type": "reset_volume_and_hidden_board_playlist",
                    "list_volume": self.playlist_repository.get_default_volume_by_playlist(self.soundboard_uuid),
                    "update_volume_after_reset" : False
                }
            )
            
    def update_board_soundboard(self):
        self._diffuser_message(
            {
                "type": "reset_volume_and_hidden_board_playlist",
                "list_volume": self.playlist_repository.get_default_volume_by_playlist(self.soundboard_uuid),
                "update_volume_after_reset" : False
            }
        )

    def _diffuser_message(self, message):
        channel_layer = get_channel_layer()
                    
        # Diffuser le message
        async_to_sync(channel_layer.group_send)(
            self.group_name,
            message
        )
        
    def _get_shared_soundboard(self):
        """Récupère le SharedSoundboard de manière asynchrone"""
        cache_key = f"shared_soundboard:{self.soundboard_uuid}:{self.token}"
        shared_soundboard = self.cache.get(cache_key)
        if shared_soundboard is not None:
            return True
            
        if self.token is None:
            return False
        
        try:
            soundboard = self.soundboard_repository.get(self.soundboard_uuid)
            if not soundboard:
                return False

            shared_soundboard = SharedSoundboardRepository().get(
                soundboard=soundboard,
                token=self.token
            )

            if not shared_soundboard:
                logger.debug(f"shared_soundboard Soundboard introuvable: soundboard : {self.soundboard_uuid} token : {self.token}")
                return False

            self.cache.set(cache_key, shared_soundboard)
            return True

        except Exception as e:
            logger.error(f"Erreur lors de la récupération du soundboard: {e}")
            return False
        