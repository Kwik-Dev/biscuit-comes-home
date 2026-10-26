-- Landscape editor skin for the page pipeline (docs/PAGE-GENERATION-PLAN.md §C.5).
-- The stock macOS skins are misnamed upstream: "Landscape" is a 590x960 portrait
-- window and "Portrait" is a 960x590 landscape window whose device points are
-- absent, so Solar2D treats the device as portrait 590x960 and rotates the
-- content. This skin declares the window and the device points consistently.
simulator =
{
	device = "desktop-1920x1080",
	screenOriginX = 0,
	screenOriginY = 0,
	screenWidth = 960,
	screenHeight = 590,
	iosPointWidth = 960,
	iosPointHeight = 590,
	deviceImage = nil,
	displayManufacturer = "Kwiksher",
	displayName = "Kwik Landscape 960x590",
	windowTitleBarName = "Kwik Editor Landscape 960x590"
}
