local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { card={} }, { kicker = { class= { "text" } } }, { title = { class= { "text" } } }, { home = { class= { "button" } } }, { plate={} }, { body = { class= { "text" } } }, { a_blink = { class= { "blink" } } }, { lbl_a_blink = { class= { "text" } } }, { a_bounce = { class= { "bounce" } } }, { lbl_a_bounce = { class= { "text" } } }, { a_linear = { class= { "linear" } } }, { lbl_a_linear = { class= { "text" } } }, { a_path = { class= { "path" } } }, { lbl_a_path = { class= { "text" } } }, { a_pulse = { class= { "pulse" } } }, { lbl_a_pulse = { class= { "text" } } }, { a_rotation = { class= { "rotation" } } }, { lbl_a_rotation = { class= { "text" } } }, { play_btn = { class= { "button" } } }, { play_lbl = { class= { "text" } } }, { pause_btn = { class= { "button" } } }, { pause_lbl = { class= { "text" } } }},
      audios = { },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { "go_home", "go_pause_a_blink", "go_pause_a_bounce", "go_pause_a_linear", "go_pause_a_path", "go_pause_a_pulse", "go_pause_a_rotation", "go_anim_play", "go_anim_pause" },
    onInit = function(UI) require("App.biscuit_design.components.shared.framing").apply(UI); require("App.biscuit_design.components.shared.capture").apply(UI) end
})
--
return scene
