local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { card={} }, { kicker = { class= { "text" } } }, { title = { class= { "text" } } }, { home = { class= { "button" } } }, { plate={} }, { body = { class= { "text" } } }, { screen = { class= { "video" } } }, { play_btn = { class= { "button" } } }, { play_lbl = { class= { "text" } } }, { pause_btn = { class= { "button" } } }, { pause_lbl = { class= { "text" } } }, { resume_btn = { class= { "button" } } }, { resume_lbl = { class= { "text" } } }, { mute_btn = { class= { "button" } } }, { mute_lbl = { class= { "text" } } }},
      audios = { },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { "go_home", "go_vplay", "go_vpause", "go_vresume", "go_vmute" },
    onInit = function(UI)
  require("App.biscuit_design.components.shared.framing").apply(UI)
  require("App.biscuit_design.components.shared.capture").apply(UI)
  end
})
--
return scene
