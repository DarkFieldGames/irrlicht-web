// Plays sound files from Emscripten's file system through the browser.
// Part of irrlicht-web, not of the original Irrlicht Engine.
#ifndef IRRLICHT_WEB_AUDIO_H_INCLUDED
#define IRRLICHT_WEB_AUDIO_H_INCLUDED

#include <emscripten.h>

namespace irrweb
{

//! Plays a sound file. Each file has one player, so playing it again restarts it.
/** \param path File to play, for example one added with --preload-file.
\param volume From 0 to 1.
\param loop Repeat until stopped. If it is already playing it carries on.
Browsers block sound until the player has clicked or pressed a key. */
inline void playSound(const char* path, double volume = 1.0, bool loop = false)
{
	EM_ASM({
		const path = UTF8ToString($0);
		const sounds = Module.irrlichtSounds || (Module.irrlichtSounds = {});
		let sound = sounds[path];
		if (!sound) {
			const url = URL.createObjectURL(new Blob([FS.readFile(path)]));
			sound = sounds[path] = new Audio(url);
		}
		sound.volume = Math.max(0, Math.min(1, $1));
		sound.loop = !!$2;
		if (sound.loop && !sound.paused) return;
		sound.currentTime = 0;
		sound.play().catch(() => {});
	}, path, volume, loop);
}

//! Stops every sound started with playSound.
inline void stopAllSounds()
{
	EM_ASM({
		for (const sound of Object.values(Module.irrlichtSounds || {})) sound.pause();
	});
}

} // end namespace irrweb

#endif
