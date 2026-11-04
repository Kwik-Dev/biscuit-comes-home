local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { card={} }, { kicker = { class= { "text" } } }, { title = { class= { "text" } } }, { home = { class= { "button" } } }, { plate={} }, { body = { class= { "text" } } },  { legend = { class= { "text" } } }, { stage = { class= { "sprite" } } }, { views_btn = { class= { "button" } } }, { views_lbl = { class= { "text" } } }, { pairs_btn = { class= { "button" } } }, { pairs_lbl = { class= { "text" } } }, { pause_btn = { class= { "button" } } }, { pause_lbl = { class= { "text" } } }, { play_btn = { class= { "button" } } }, { play_lbl = { class= { "text" } } }},
      audios = { },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { "go_home", "go_views", "go_pairs", "go_pause", "go_play" },
    onInit = function(UI) require("App.biscuit_design.components.shared.framing").apply(UI); require("App.biscuit_design.components.shared.capture").apply(UI) end
})
--
return scene
