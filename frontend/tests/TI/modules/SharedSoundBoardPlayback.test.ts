import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import SharedSoundBoardWebSocket from '@/modules/SharedSoundBoardWebSocket';

vi.mock('@/modules/UpdateVolumeElement', () => ({ default: class { update() {} } }));

class FakeWebSocket {
    static current: FakeWebSocket;
    onmessage: ((event: MessageEvent) => void) | null = null;

    constructor() {
        FakeWebSocket.current = this;
    }

    close() {}
}

describe('SharedSoundBoardPlayback integration', () => {
    beforeEach(() => {
        vi.stubGlobal('WebSocket', FakeWebSocket);
        vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue(undefined);
        document.body.innerHTML = `
            <div id="active-WS" data-url="wss://example.test"></div>
            <button id="playlist-one" data-playlist-id="one" data-playlist-type="music"
                data-playlist-fadeintype="disabled" data-playlist-fadeoffonstoptype="disabled"></button>
            <div id="players"></div>
        `;
        SharedSoundBoardWebSocket.setNewInstance('wss://example.test');
    });

    afterEach(() => {
        SharedSoundBoardWebSocket.resetInstance();
        vi.restoreAllMocks();
        vi.unstubAllGlobals();
        document.body.innerHTML = '';
    });

    it('applies the master position to the matching audio after metadata, but not the next track', () => {
        const receive = (type: string, data: object) => FakeWebSocket.current.onmessage?.({
            data: JSON.stringify({ type, data }),
        } as MessageEvent);
        receive('music_start', { playlist_uuid: 'one', url_music: '/track/1', playback_id: 'first' });
        const first = document.querySelector<HTMLAudioElement>('#players audio')!;
        receive('music_seek', { playlist_uuid: 'one', playback_id: 'first', position: 30 });
        expect(first.currentTime).toBe(0);
        first.dispatchEvent(new Event('loadedmetadata'));
        expect(first.currentTime).toBe(30);

        receive('music_start', { playlist_uuid: 'one', url_music: '/track/2', playback_id: 'second' });
        const second = document.querySelectorAll<HTMLAudioElement>('#players audio')[1];
        receive('music_seek', { playlist_uuid: 'one', playback_id: 'first', position: 35 });
        second.dispatchEvent(new Event('loadedmetadata'));
        expect(second.currentTime).toBe(0);
    });
});