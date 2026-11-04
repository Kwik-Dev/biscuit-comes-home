local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { card={} }, { kicker = { class= { "text" } } }, { title = { class= { "text" } } }, { home = { class= { "button" } } }, { plate={} }, { body = { class= { "text" } } }, { meter={} }, { info = { class= { "text" } } }, { blip_btn = { class= { "button" } } }, { blip_lbl = { class= { "text" } } }, { ambience_btn = { class= { "button" } } }, { ambience_lbl = { class= { "text" } } }, { stop_btn = { class= { "button" } } }, { stop_lbl = { class= { "text" } } }, { fade_btn = { class= { "button" } } }, { fade_lbl = { class= { "text" } } }},
      audios = {
  long = { "design_ambience" }, short = { "design_blip" } },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { "go_home", "go_blip", "go_amb", "go_stop", "go_fade" },
    onInit = function(UI) require("App.biscuit_design.components.shared.framing").apply(UI); require("App.biscuit_design.components.shared.capture").apply(UI) end
})
--
return scene
