local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { card={} }, { kicker = { class= { "text" } } }, { title = { class= { "text" } } }, { home = { class= { "button" } } }, { plate={} }, { body = { class= { "text" } } }, { p_r1={} }, { p_r2={} }, { p_r3={} }, { r1_txt = { class= { "text" } } }, { r2_txt = { class= { "text" } } }, { r3_txt = { class= { "text" } } }, { frame = { class= { "group" } } }, { probe = { class= { "pulse" } } }, { hideframe_btn = { class= { "button" } } }, { hideframe_lbl = { class= { "text" } } }},
      audios = { },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { "go_home", "go_hideframe" },
    onInit = function(UI) require("App.biscuit_design.components.shared.framing").apply(UI); require("App.biscuit_design.components.shared.capture").apply(UI) end
})
--
return scene
