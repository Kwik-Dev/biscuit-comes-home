local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = {  { title = { class= { "text" } } }, { th_group={} }, { hb_group = { class= { "button" } } }, { hl_group = { class= { "text" } } }, { th_group_annotated={} }, { hb_group_annotated = { class= { "button" } } }, { hl_group_annotated = { class= { "text" } } }, { th_text={} }, { hb_text = { class= { "button" } } }, { hl_text = { class= { "text" } } }, { th_text_themed={} }, { hb_text_themed = { class= { "button" } } }, { hl_text_themed = { class= { "text" } } }, { th_image={} }, { hb_image = { class= { "button" } } }, { hl_image = { class= { "text" } } }, { th_sprite={} }, { hb_sprite = { class= { "button" } } }, { hl_sprite = { class= { "text" } } }, { th_sprite_texturepacker={} }, { hb_sprite_texturepacker = { class= { "button" } } }, { hl_sprite_texturepacker = { class= { "text" } } }, { th_sprite_animate={} }, { hb_sprite_animate = { class= { "button" } } }, { hl_sprite_animate = { class= { "text" } } }, { th_audio={} }, { hb_audio = { class= { "button" } } }, { hl_audio = { class= { "text" } } }, { th_sync={} }, { hb_sync = { class= { "button" } } }, { hl_sync = { class= { "text" } } }, { th_video={} }, { hb_video = { class= { "button" } } }, { hl_video = { class= { "text" } } }, { th_video_png={} }, { hb_video_png = { class= { "button" } } }, { hl_video_png = { class= { "text" } } }, { th_animation={} }, { hb_animation = { class= { "button" } } }, { hl_animation = { class= { "text" } } }, { th_interaction={} }, { hb_interaction = { class= { "button" } } }, { hl_interaction = { class= { "text" } } }, { th_record={} }, { hb_record = { class= { "button" } } }, { hl_record = { class= { "text" } } }, { grid_panel={} }, { bg={} }},
      audios = { },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { "go_group", "go_group_annotated", "go_text", "go_text_themed", "go_image", "go_sprite", "go_sprite_texturepacker", "go_sprite_animate", "go_audio", "go_sync", "go_video", "go_video_png", "go_animation", "go_interaction", "go_record" },
    onInit = function(UI) require("App.biscuit_design.components.shared.framing").apply(UI); require("App.biscuit_design.components.shared.capture").apply(UI) end
})
--
return scene
