import json
import asyncio
from types import SimpleNamespace
from unittest.mock import patch
from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase, RequestFactory, tag, override_settings
from asgiref.sync import sync_to_async
from main.architecture.persistence.models.SoundBoard import SoundBoard
from main.architecture.persistence.models.SharedSoundboard import SharedSoundboard
from django.contrib.auth import get_user_model
from parameters.routing import application
from main.domain.common.service.SharedSoundboardService import SharedSoundboardService

User = get_user_model()

# NOSONAR
@tag('integration')
@override_settings(CHANNEL_LAYERS={
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
})
class SharedSoundboardConsumerAsyncTest(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        # Initialisation synchrone (TransactionTestCase -> DB accessible)
        self.user = User.objects.create_user(username='u1', email='u1@ex.com', password='pass') # NOSONAR
        self.soundboard = SoundBoard.objects.create(user=self.user, name='SB')
        self.shared = SharedSoundboard.objects.create(soundboard=self.soundboard)

    async def test_connect_and_broadcast_music_start(self):
        communicator1 = WebsocketCommunicator(application, f"/shared/ws/{self.soundboard.uuid}/{self.shared.token}")
        connected1, _ = await communicator1.connect()
        assert connected1

        communicator2 = WebsocketCommunicator(application, f"/shared/ws/{self.soundboard.uuid}/{self.shared.token}")
        connected2, _ = await communicator2.connect()
        assert connected2

        payload = {
            'type': 'music_start',
            'track': 'track1',
            'playlist_uuid': 'pl-123',
            'url_music': 'http://example.com/music.mp3', #NOSONAR Test URL
            'playback_id': '123',
        }
        await communicator1.send_json_to(payload)

        # communicator1 ne doit pas recevoir son propre message (on attend brièvement et on vérifie timeout)
        try:
            await asyncio.wait_for(communicator1.receive_json_from(), timeout=0.2)
            self.fail("Le premier client ne devrait pas recevoir son propre message")
        except asyncio.TimeoutError:
            pass  # Comportement attendu

        response2 = await communicator2.receive_json_from()
        self.assertEqual(response2['type'], 'music_start')
        self.assertEqual(response2['data']['track'], 'track1')
        self.assertEqual(response2['data']['playback_id'], '123')

        await communicator1.disconnect()
        await communicator2.disconnect()

    def test_stream_service_broadcasts_playback_id_for_regular_and_proposal_tracks(self):
        request = RequestFactory().get('/stream', {'i': '123'})
        service = SharedSoundboardService(request, self.soundboard.uuid)
        track = SimpleNamespace(id=42)
        playlist_uuid = self.soundboard.uuid
        proposal_uuid = self.shared.token
        with patch.object(service, '_get_shared_soundboard', return_value=True), patch.object(service, '_diffuser_message') as broadcast:
            service.music_start(playlist_uuid, track)
            service.proposal_music_start(proposal_uuid, playlist_uuid, track)
        self.assertEqual(broadcast.call_count, 2)
        for call in broadcast.call_args_list:
            self.assertEqual(call.args[0]['playback_id'], '123')

    async def test_invalid_params_close(self):
        communicator = WebsocketCommunicator(application, f"/shared/ws/{self.soundboard.uuid}/WRONGTOKEN")
        connected, _ = await communicator.connect()
        # La connexion devrait échouer ou se fermer rapidement (connected peut être False)
        if connected:
            await asyncio.sleep(0.1)
        # Disconnect (idempotent si déjà fermé)
        await communicator.disconnect()

    async def test_broadcast_music_seek_including_zero_position(self):
        communicator1 = WebsocketCommunicator(application, f"/shared/ws/{self.soundboard.uuid}/{self.shared.token}")
        communicator2 = WebsocketCommunicator(application, f"/shared/ws/{self.soundboard.uuid}/{self.shared.token}")
        self.assertTrue((await communicator1.connect())[0])
        self.assertTrue((await communicator2.connect())[0])

        payload = {
            'type': 'music_seek',
            'data': {'playlist_uuid': 'pl-123', 'playback_id': '123', 'position': 0},
        }
        await communicator1.send_json_to(payload)
        self.assertEqual(await communicator2.receive_json_from(), payload)
        self.assertTrue(await communicator1.receive_nothing())

        await communicator1.disconnect()
        await communicator2.disconnect()
