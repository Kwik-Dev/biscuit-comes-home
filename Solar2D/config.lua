application = {
	content =
	{
		fps = 60,
		-- Landscape page (docs/PAGE-GENERATION-PLAN.md §C.5/§C.6): author the
		-- content space as the editor's landscape skin (960x590) and letterbox it,
		-- so display.contentWidth/Height are stable and the plugin's 480x320
		-- design space lands centred. config.lua is otherwise always portrait.
		width = 590,
		height = 960,
		scale = "letterbox",
		-- width = 320,
		-- height = 480,
		-- scale = "adaptive",
		xAlign = "center",
		yAlign = "center",

		imageSuffix =
		{
			["@2x"] = 2.000,
			["@4x"] = 4.000
		},
    license =
    {
        google =
        {
            key = "Please set your google license key",
        },
    },
	},
 }