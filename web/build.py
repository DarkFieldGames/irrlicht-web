#!/usr/bin/env python3
"""Compile Irrlicht for the web, into lib/Web/libIrrlicht.a.

    python3 web/build.py             build the library
    python3 web/build.py --example   also build web/example into web/example/build

Needs GNU make and Emscripten. Emscripten is found through EMSDK, then PATH,
then ~/emsdk. Set JOBS to limit how many compilers run at once.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "lib/Web/libIrrlicht.a"
# Leaves out everything that needs a desktop, OpenGL or Direct3D.
DEFINES = ("-DIRRLICHT_EXPORTS=1 -D_IRR_COMPILE_WITH_SDL_DEVICE_ -DNO_IRR_COMPILE_WITH_X11_ "
           "-DNO_IRR_COMPILE_WITH_CONSOLE_DEVICE_ -DNO_IRR_COMPILE_WITH_OPENGL_ "
           "-DNO_IRR_COMPILE_WITH_JOYSTICK_EVENTS_")


def find_emscripten():
    folders = []
    if os.environ.get("EMSDK"):
        folders.append(Path(os.environ["EMSDK"]) / "upstream/emscripten")
    if shutil.which("em++"):
        folders.append(Path(shutil.which("em++")).resolve().parent)
    folders.append(Path.home() / "emsdk/upstream/emscripten")
    for folder in folders:
        if (folder / "em++").is_file():
            return folder
    sys.exit("Emscripten was not found. Install emsdk, then set EMSDK to its folder.\n"
             "https://emscripten.org/docs/getting_started/downloads.html")


def run(command, cwd=ROOT):
    command = [str(part) for part in command]
    print(" ".join(command), flush=True)
    if subprocess.run(command, cwd=cwd).returncode:
        sys.exit(f"{Path(command[0]).name} failed.")


def build_library(emscripten):
    if not shutil.which("make"):
        sys.exit("make was not found. Install it and try again.")
    jobs = os.environ.get("JOBS", str(os.cpu_count() or 2))
    run(["make", f"-j{jobs}", "staticlib", "NDEBUG=1", "SYSTEM=Web",
         f"CXX={emscripten}/em++", f"CC={emscripten}/emcc", f"AR={emscripten}/emar",
         "CXXFLAGS=-O2 -w -fno-exceptions -fno-rtti -std=gnu++11", "CFLAGS=-O2",
         f"CPPFLAGS=-I../../include -Izlib -Ijpeglib -Ilibpng {DEFINES}"],
        cwd=ROOT / "source/Irrlicht")


def build_example(emscripten):
    example = ROOT / "web/example"
    output = example / "build"
    output.mkdir(exist_ok=True)
    run([emscripten / "em++", "-O2", "-std=c++11", f"-I{ROOT}/include", f"-I{ROOT}/web",
         example / "main.cpp", LIBRARY, "-sUSE_SDL=1", "-sALLOW_MEMORY_GROWTH=1",
         "--preload-file", f"{ROOT}/media/ball.wav@/ball.wav",
         "--shell-file", example / "shell.html", "-o", output / "index.html"])
    print("Built web/example/build. To see it, run:\n"
          "  python3 -m http.server --bind 127.0.0.1 --directory web/example/build")


def main():
    parser = argparse.ArgumentParser(description="Compile Irrlicht for the web.")
    parser.add_argument("--example", action="store_true", help="also build web/example")
    args = parser.parse_args()
    emscripten = find_emscripten()
    build_library(emscripten)
    print(f"Built {LIBRARY.relative_to(ROOT)}")
    if args.example:
        build_example(emscripten)


if __name__ == "__main__":
    main()
