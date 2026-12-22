// A cube that turns with the arrow keys. Each press also plays a sound.
#include <irrlicht.h>
#include <emscripten.h>
#include "irrlicht_web_audio.h"

using namespace irr;

static IrrlichtDevice* device = 0;
static scene::ISceneNode* cube = 0;

class KeyReceiver : public IEventReceiver
{
public:
	virtual bool OnEvent(const SEvent& event)
	{
		if (event.EventType != EET_KEY_INPUT_EVENT || !event.KeyInput.PressedDown || !cube)
			return false;
		f32 turn = 0;
		if (event.KeyInput.Key == KEY_LEFT)
			turn = 15;
		else if (event.KeyInput.Key == KEY_RIGHT)
			turn = -15;
		else
			return false;
		cube->setRotation(cube->getRotation() + core::vector3df(0, turn, 0));
		irrweb::playSound("ball.wav", 0.5);
		return true;
	}
};

static void frame()
{
	device->run();
	video::IVideoDriver* driver = device->getVideoDriver();
	driver->beginScene(true, true, video::SColor(255, 20, 30, 45));
	device->getSceneManager()->drawAll();
	driver->endScene();
}

int main()
{
	static KeyReceiver receiver;
	device = createDevice(video::EDT_BURNINGSVIDEO, core::dimension2d<u32>(640, 480), 32,
		false, false, false, &receiver);
	if (!device)
		return 1;
	scene::ISceneManager* scene = device->getSceneManager();
	cube = scene->addCubeSceneNode(10);
	cube->setRotation(core::vector3df(15, 30, 0));
	scene->addLightSceneNode(0, core::vector3df(20, 30, -40), video::SColorf(1.0f, 0.8f, 0.5f), 200);
	scene->addCameraSceneNode(0, core::vector3df(0, 10, -30), core::vector3df(0, 0, 0));
	// The browser calls frame() each time it is ready to draw.
	emscripten_set_main_loop(frame, 0, 1);
}
