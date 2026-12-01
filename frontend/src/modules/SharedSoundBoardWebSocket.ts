import Cookie from '@/modules/General/Cookie';
import { ButtonPlaylistFinder } from '@/modules/ButtonPlaylist';
import { MusicElementFactory } from '@/modules/MusicElementFactory';
import UpdateVolumeElement from '@/modules/UpdateVolumeElement';
import { SoundBoardManager } from '@/modules/SoundBoardManager';
import { MixerElement } from "@/modules/MixerElement";
import { UpdateVolumePlaylist } from '@/modules/UpdateVolumePlaylist';
import ConsoleCustom from '@/modules/General/ConsoleCustom';
import ConsoleTesteur from '@/modules/General/ConsoleTesteur';
import SoundBoardEventListener from '@/modules/SoundBoardEventListener';
import StreamConnectionWarmup from '@/modules/StreamConnectionWarmup';
import type { MusicElement } from '@/modules/MusicElement';

type DataMusic = {
    'track': number | null
    'playlist_uuid': string,
    'url_music': string | null
    'playback_id'?: string | null
}
type DataMusicSeek = {
    'playlist_uuid': string,
    'playback_id': string,
    'position': number
}
type DataMixer = {
    'typeMixer': string
    'value': number
}
type DataVolumePlaylist = {
    'playlist_uuid': string
    'volume': number
}
type DataUpdateDefaultVolumePlaylist = {
    'list_volume': JSON,
    'update_volume_after_reset': boolean
}
type WebSocketResponse = {
    'type': string
    'data': DataMusic | DataMusicSeek | DataMixer | DataVolumePlaylist | DataUpdateDefaultVolumePlaylist
}
type DataVolumePlayOnMaster = {
    'playlist_uuid': string
}

class SharedSoundBoardWebSocket {
    private static instance: SharedSoundBoardWebSocket | null = null;
    private readonly url: string;
    private readonly master: boolean;
    private socket: WebSocket | null = null;
    private readonly playing = new Map<string, { playbackId: string | null, music: MusicElement }>();

    private constructor(url: string, master: boolean = false) {
        this.url = url;
        this.master = master;
        ConsoleTesteur.log(`WebSocket instance created. Master: ${this.master}`);
    }

    public static setNewInstance(url: string, master: boolean = false): void {
        if (SharedSoundBoardWebSocket.instance) {
            SharedSoundBoardWebSocket.instance.close();
        }
        ConsoleTesteur.log(`WebSocket listen : ${url}`);
        SharedSoundBoardWebSocket.instance = new SharedSoundBoardWebSocket(url, master);
        SharedSoundBoardWebSocket.instance.start();
    }

    public static getSlaveInstance(url: string): SharedSoundBoardWebSocket {
        ConsoleTesteur.log(`WebSocket listen : ${url}`);
        SharedSoundBoardWebSocket.instance ??= new SharedSoundBoardWebSocket(url, false);
        return SharedSoundBoardWebSocket.instance;
    }

    public static getMasterInstance(): SharedSoundBoardWebSocket {
        if (!SharedSoundBoardWebSocket.instance) {
            const urlBase64 = Cookie.get('WebSocketUrl');
            if (!urlBase64) {
                throw new Error('URL is required for first instantiation');
            }
            const url = atob(urlBase64);
            SharedSoundBoardWebSocket.instance = new SharedSoundBoardWebSocket(url, true);
            SharedSoundBoardWebSocket.instance.start();
        }
        ConsoleTesteur.log(`WebSocket listen : ${SharedSoundBoardWebSocket.instance.url}`);
        return SharedSoundBoardWebSocket.instance;
    }

    public static resetInstance(): void {
        if (SharedSoundBoardWebSocket.instance?.socket) {
            SharedSoundBoardWebSocket.instance.socket.close();
        }
        SharedSoundBoardWebSocket.instance = null;
    }

    public start(): void {
        // Éviter de créer plusieurs connexions WebSocket
        if (this.socket) {
            if (this.socket.readyState === WebSocket.OPEN) {
                ConsoleCustom.log('WebSocket is already connected.');
                return;
            }
            if (this.socket.readyState === WebSocket.CONNECTING) {
                ConsoleCustom.log('WebSocket is already connecting.');
                return;
            }
        }

        try {
            this.socket = new WebSocket(this.url);

            this.socket.onopen = (_event) => {
                ConsoleCustom.log('WebSocket is connected.');
            };

            this.socket.onmessage = (event) => {
                this.responseProcessing(JSON.parse(event.data) as WebSocketResponse);
            };

            this.socket.onclose = (event) => {
                if (event.wasClean) {
                    ConsoleCustom.log(`Connection closed cleanly, code=${event.code}, reason=${event.reason}`);
                } else {
                    ConsoleCustom.log('Connection died');
                }

                this.socket = null;
            };

            this.socket.onerror = (error) => {
                ConsoleCustom.log('WebSocket Error:', error);
            };
        } catch (error) {
            console.error('Error during WebSocket initialization:', error);
        }

    }

    public close(): void {
        if (this.socket) {
            this.socket.close();
            this.socket = null;
        }
    }

    public getConnectionState(): number | null {
        return this.socket?.readyState ?? null;
    }

    public sendMessage(data: object): boolean {
        if (!this.socket || !this.isConnected()) {
            ConsoleCustom.error('WebSocket is not connected. Cannot send message.');
            return false;
        }

        try {
            const jsonString = JSON.stringify(data);
            this.socket.send(jsonString);
            ConsoleCustom.log('Message envoyé:', data);
            return true;
        } catch (error) {
            ConsoleCustom.error('Erreur lors de l\'envoi du message:', error);
            return false;
        }
    }

    private isConnected(): boolean {
        return this.socket?.readyState === WebSocket.OPEN;
    }


    private responseProcessing(response: WebSocketResponse): void {
        ConsoleCustom.log('Message reçu:', response);
        ConsoleTesteur.log(`WebSocket response : ${JSON.stringify(response)}`);
        ConsoleCustom.log('master', this.master);
        if (this.master) {
            this.masterProcessing(response);
        } else {
            this.slaveProcessing(response);
        }

    }

    private masterProcessing(response: WebSocketResponse): void {
        switch (response.type) {
            case 'player_play_on_master':
                this.playerPlayOnMaster(response.data as DataVolumePlayOnMaster);
                ConsoleCustom.log('▶️ Démarrage musique de la part d\'un joueur:', response);
                ConsoleTesteur.log(`player_play_on_master from player`);
                return;
        }
    }

    private slaveProcessing(response: WebSocketResponse): void {
        switch (response.type) {
            case 'music_start':
                ConsoleCustom.log('▶️ Démarrage musique:', response);
                ConsoleTesteur.log(`music_start`);
                this.startMusic(response.data as DataMusic);
                return;
            case 'music_seek':
                this.seekMusic(response.data as DataMusicSeek);
                return;
            case 'music_stop':
                this.stopMusic(response.data as DataMusic);
                ConsoleTesteur.log(`music_stop`);
                ConsoleCustom.log('⏹️ Arrêt musique:', response);
                return;
            case 'music_stop_all':
                this.stopAllMusic();
                ConsoleTesteur.log(`music_stop_all`);
                ConsoleCustom.log('⏹️ Arrêt toutes musiques:', response);
                return;
            case 'reset_volume_and_hidden_board_playlist':
                ConsoleTesteur.log(`reset_volume_and_hidden_board_playlist`);
                ConsoleCustom.log('⏹️ reset_soundboard_player:', response);
                this.resetVolumePlaylist(response.data as DataUpdateDefaultVolumePlaylist);
                this.resetBoardHiddenPlaylist();
                return;
            case 'mixer_update':
                this.updateMixer(response.data as DataMixer);
                ConsoleCustom.log('🔄 update mixer:', response);
                ConsoleTesteur.log(`mixer_update`);
                return;
            case 'playlist_update_volume':
                this.updateVolumePlaylist(response.data as DataVolumePlaylist);
                ConsoleCustom.log('🔄 update volume playlist:', response);
                ConsoleTesteur.log(`playlist_update_volume`);
                return;
            default:
                ConsoleCustom.error('❌ Erreur:', response);
                ConsoleTesteur.log(`Unknown response type: ${response.type}`);
                return;

        }
    }

    private startMusic(data: DataMusic): void {
        if (!data.url_music) return;

        const buttonPlaylist = ButtonPlaylistFinder.search(data.playlist_uuid);
        if (!buttonPlaylist) return;

        const musicElement = MusicElementFactory.fromButtonPlaylist(buttonPlaylist);
        this.playing.set(data.playlist_uuid, { playbackId: data.playback_id ?? null, music: musicElement });
        buttonPlaylist.active();
        (new UpdateVolumeElement(musicElement)).update();
        musicElement.addToDOM();
        musicElement.setSpecificMusic(data.url_music);
        musicElement.play(false);
    }

    private seekMusic(data: DataMusicSeek): void {
        const playing = this.playing.get(data.playlist_uuid);
        if (playing && playing.playbackId === data.playback_id && Number.isFinite(data.position) && data.position >= 0) {
            playing.music.seek(data.position);
        }
    }

    private stopMusic(data: DataMusic): void {
        this.playing.delete(data.playlist_uuid);
        const buttonPlaylist = ButtonPlaylistFinder.search(data.playlist_uuid);
        if (!buttonPlaylist) return;
        SoundBoardManager.removePlaylist(buttonPlaylist);
    }

    private stopAllMusic(): void {
        this.playing.clear();
        SoundBoardManager.deleteAllMusicPlaylist();
    }

    private resetVolumePlaylist(data: DataUpdateDefaultVolumePlaylist): void {
        for (const [uui, object] of Object.entries(data as { [key: string]: any })) {
            const buttonPlaylist = ButtonPlaylistFinder.search(uui);
            if (buttonPlaylist && buttonPlaylist.getVolume() != object.volume) {
                buttonPlaylist.setVolume(object.volume)
                const eventUpdateVolumePlaylist = new UpdateVolumePlaylist(buttonPlaylist);
                eventUpdateVolumePlaylist.clearCache();
                if (data.update_volume_after_reset) {
                    eventUpdateVolumePlaylist.updateVolume(object.volume)
                }
            }
        }
    }

    /**
     * Rafraîchit le panneau partagé du soundboard après une remise à zéro des volumes.
     *
     * Why: quand le serveur renvoie une liste de playlists masquées/volumes par défaut,
     * le DOM doit être rechargé pour refléter le nouvel état sans perdre les derniers
     * états d'activation enregistrés côté client.
     *
     * How: on récupère l'élément de refresh (`#shared-board-refresh`), on charge le HTML
     * du board via un GET AJAX, on rebranche les écouteurs DOM, puis on réapplique les
     * `data-last-activation` conservés avant le remplacement du fragment HTML. Enfin, on
     * initialise le warmup des connexions de streaming pour les nouvelles sources.
     */
    private resetBoardHiddenPlaylist(): void {
        const refreshElement = document.getElementById('shared-board-refresh');
        const board = document.getElementById('template-shared-volume');
        const refreshUrl = refreshElement?.dataset.urlRefreshBoard;
        if (refreshUrl && board) {
            fetch(refreshUrl, {
                method: 'GET',
            })
                .then(response => {
                    if (!response.ok) {
                        throw new Error(`Échec du rafraîchissement du soundboard: ${response.status}`);
                    }
                    return response.text();
                })
                .then((body) => {
                    const list = SharedSoundBoardWebSocket.getLastActivationList();
                    const refreshedBoard = new DOMParser()
                        .parseFromString(body, 'text/html')
                        .getElementById('template-shared-volume');
                    if (!refreshedBoard) {
                        throw new Error('Le tableau actualisé est absent de la réponse.');
                    }
                    board.replaceWith(refreshedBoard);
                    new SoundBoardEventListener().addEventListenerDom();
                    for (const [id, lastActivation] of Object.entries(list)) {
                        const buttonPlaylist = ButtonPlaylistFinder.search(id);
                        if (buttonPlaylist) {
                            buttonPlaylist.dataset.lastActivation = lastActivation;
                        }
                    }
                    new StreamConnectionWarmup().initialize();
                })
                .catch(error => {
                    ConsoleCustom.error('Erreur lors de la requête AJAX:', error);
                });
        } else if (!board) {
            ConsoleCustom.error('Impossible de rafraîchir le soundboard partagé: tableau introuvable.');
        }
    }

    private updateMixer(data: DataMixer): void {
        new MixerElement(data.typeMixer).update(data.value);
    }

    private updateVolumePlaylist(data: DataVolumePlaylist): void {
        const buttonPlaylist = ButtonPlaylistFinder.search(data.playlist_uuid);
        if (!buttonPlaylist) return;
        let eventUpdateVolumePlaylist = new UpdateVolumePlaylist(buttonPlaylist);
        eventUpdateVolumePlaylist.updateVolume(data.volume);
    }

    private playerPlayOnMaster(data: DataVolumePlayOnMaster): void {
        console.group('playerPlayOnMaster');
        if (!data.playlist_uuid) return;
        const buttonPlaylist = ButtonPlaylistFinder.search(data.playlist_uuid);
        if (!buttonPlaylist) return;
        buttonPlaylist.active();
        SoundBoardManager.addPlaylist(buttonPlaylist);
        console.groupEnd();
    }

    public static getLastActivationList(): Record<string, string> {
        const result: Record<string, string> = {};
        const elements = document.querySelectorAll('[data-last-activation]');
        
        for(const element of elements) {
            if (element instanceof HTMLElement) {
                const lastActivation = element.dataset.lastActivation;
                const id = element.dataset.id;
                
                if (lastActivation && lastActivation !== '0' && id) {
                    result[id] = lastActivation;
                }
            }
        }
        
        return result;
    }
}

export default SharedSoundBoardWebSocket;