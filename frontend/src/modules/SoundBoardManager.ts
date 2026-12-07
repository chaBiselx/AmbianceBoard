import ConsoleCustom from '@/modules/General/ConsoleCustom';
import ConsoleTesteur from '@/modules/General/ConsoleTesteur';
import { ButtonPlaylist, ListingButtonPlaylist } from '@/modules/ButtonPlaylist';
import { ListingAudioElement } from '@/modules/MusicElementSearcher';
import { MusicElementFactory } from '@/modules/MusicElementFactory';
import UpdateVolumeElement from '@/modules/UpdateVolumeElement';


class SoundBoardManager {
    static createPlaylistLink(buttonPlaylist: ButtonPlaylist, applyStartPosition = true) {
        ConsoleTesteur.log('createPlaylistLink', buttonPlaylist);

        const musicElement = MusicElementFactory.fromButtonPlaylist(buttonPlaylist);
        (new UpdateVolumeElement(musicElement)).update();
        musicElement.addToDOM();
        musicElement.play(applyStartPosition);
    }

    static addPlaylist(buttonPlaylist: ButtonPlaylist) {
        let audioElement = document.getElementsByClassName(`playlist-audio-${buttonPlaylist.idPlaylist}`);
        if (audioElement.length == 0) {

            SoundBoardManager.deleteSameTypePlaylist(buttonPlaylist);
            SoundBoardManager.createPlaylistLink(buttonPlaylist);

        } else {
            buttonPlaylist.disactive();
            // Collect all elements before deleting (FadeOffOnStop delays removal)
            const elements = Array.from(audioElement) as HTMLAudioElement[];
            for(const element of elements) {
                MusicElementFactory.fromAudioElement(element).delete();
            }
        }

    }

    static removePlaylist(buttonPlaylist: ButtonPlaylist) {
        const audioElement = document.getElementsByClassName(`playlist-audio-${buttonPlaylist.idPlaylist}`) as HTMLCollectionOf<HTMLAudioElement>;
        // Collect all elements before deleting (FadeOffOnStop delays removal)
        const elements = Array.from(audioElement);
        for(const element of elements) {
            MusicElementFactory.fromAudioElement(element).delete();
        }
    }

    static deleteSameTypePlaylist(ButtonPlaylist: ButtonPlaylist) {
        ConsoleTesteur.log('deleteSameTypePlaylist' , ButtonPlaylist.singleConcurrentread);
        if (ButtonPlaylist.singleConcurrentread) {
            const listingMusicElement = ListingAudioElement.getListingAudioElement(ButtonPlaylist.playlistType);
            for (let musicElement of listingMusicElement) {
                ConsoleCustom.log("remove", musicElement);
                musicElement.delete();
            }
            const listingButtonPlaylist = ListingButtonPlaylist.getListingAudioElement(ButtonPlaylist.playlistType);
            for (let buttonPlaylist of listingButtonPlaylist) {
                if (buttonPlaylist.idPlaylist === ButtonPlaylist.idPlaylist) {
                    continue;
                }
                ConsoleCustom.log("disactive", buttonPlaylist);
                buttonPlaylist.disactive();
            }
        }
    }

    
    static deleteAllMusicPlaylist() {
        ConsoleCustom.log('deleteAllPlaylist');
        const listingMusicElement = ListingAudioElement.getListAllAudio();
        for (let musicElement of listingMusicElement) {
            ConsoleCustom.log("remove", musicElement);
            musicElement.delete();
        }
   
    }




}

export { SoundBoardManager };