# irrlicht-web

The [Irrlicht Engine](http://irrlicht.sourceforge.net/) with changes that let C++ games built on it run in a web browser, using [Emscripten](https://emscripten.org/).

This is an unofficial, modified version. It is not made or supported by the Irrlicht developers. It is based on Irrlicht 1.9 alpha, from [zaki/irrlicht](https://github.com/zaki/irrlicht) at commit `97472da9`. The original readme is [readme.txt](readme.txt).

Used by [Khan Dema](https://github.com/DarkFieldGames/Khan-Dema) and [Hypermaze](https://github.com/staircase27/hypermaze).

## What works

- Drawing with Irrlicht's Burning's Video software renderer, `EDT_BURNINGSVIDEO`. There is no WebGL, so nothing is drawn by the graphics card. Small windows such as 640×480 work best.
- Keyboard and mouse input, through Irrlicht's SDL device.
- Sound, with the small helper in `web/irrlicht_web_audio.h`.

OpenGL, Direct3D and joysticks are not available in the web build. The older `EDT_SOFTWARE` renderer has not been adapted.

## Build it

You need Python 3.7 or newer, GNU make and Emscripten. It is built and tested with Emscripten 5.0.7 on Linux.

```sh
python3 web/build.py --example
python3 -m http.server --bind 127.0.0.1 --directory web/example/build
```

Then open http://127.0.0.1:8000/. Leave out `--example` to build only `lib/Web/libIrrlicht.a`.

## Use it in your game

Compile your game with `em++` and link the library:

```sh
em++ -O2 -std=c++11 -Iirrlicht-web/include -Iirrlicht-web/web main.cpp \
  irrlicht-web/lib/Web/libIrrlicht.a \
  -sUSE_SDL=1 -sALLOW_MEMORY_GROWTH=1 \
  --preload-file media --shell-file page.html -o index.html
```

[web/example](web/example) is a complete game and page to start from.

**Let the browser draw.** A `while (device->run())` loop freezes the page. Either move the loop body into a function and pass it to `emscripten_set_main_loop`, or keep the loop, call `emscripten_sleep(16)` in it, and add `-sASYNCIFY` when linking.

**Set up the page.** Your page needs a canvas, given to Emscripten as `Module.canvas`. If you set `Module.onFirstFrame`, it is called once when the first frame has been drawn, which is a good time to hide a loading message.

**Play sounds.** Include `irrlicht_web_audio.h`:

```cpp
irrweb::playSound("media/music.ogg", 0.5, true); // half volume, looping
irrweb::stopAllSounds();
```

## What is changed

Two original files are changed, and every change is inside an `__EMSCRIPTEN__` check: `include/IrrCompileConfig.h` and `source/Irrlicht/CIrrDeviceSDL.cpp`. Everything else that was added is in `web/`, `.github/`, this file and `.gitignore`.

## Licence

The Irrlicht Engine licence in [readme.txt](readme.txt) applies to the engine, and to the changes and additions here. Irrlicht includes zlib, libpng, bzip2 and the Independent JPEG Group's code, which have their own licences in `source/Irrlicht`.
