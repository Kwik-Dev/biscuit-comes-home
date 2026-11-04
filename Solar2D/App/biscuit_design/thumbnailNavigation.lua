local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = {  { title = { class= { "text" } } }, { subtitle = { class= { "text" } } }, { bg={} }},
      audios = { },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { },
    onInit = function(UI) require("App.biscuit_design.components.shared.framing").apply(UI); require("App.biscuit_design.components.shared.capture").apply(UI); require("App.biscuit_design.components.shared.thumbnail_nav").create(UI) end
})
--
return scene
