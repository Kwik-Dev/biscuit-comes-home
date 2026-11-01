local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  properties = {
    
    target = "screen",
    loop     = true,
    rewind   = "true",
    isLocal  = true,
    url      = "videos/design_slate.mp4",
    autoPlay = false,
    keepImage = true,
    
  },
  actions = {
    
    onCompelete = ""
    
  },
  layerProps = layerProps
}
--
M.singleNames = {"PagePrevM", "PageNextM"}
--
M.x = layerProps.x
M.y = layerProps.y
--
local baseVideo = require("components.kwik.layer_video").set(M)
local originalDidShow = baseVideo.didShow
function baseVideo:didShow(UI)
  if originalDidShow then originalDidShow(UI) end
  if UI.videos ~= nil then
    local player = UI.videos[self.properties.target .. "_video"] or UI.videos[self.properties.target]
    UI.videos[self.properties.target] = player
    -- native video on macOS has play/pause/seek but no resume/unmute; the generated go_vresume
    -- command calls obj:resume() and crashed the page ("attempt to call method 'resume'").
    if player ~= nil then
      player.resume = player.resume or function(self) self:play() end
      player.unmute = player.unmute or function(self) self.isMuted = false end
      -- "play" on a finished video should rewind first: native play() resumes from where it stopped,
      -- so tapping play after the slate ends looked like nothing happened (operator report).
      if player.rewindAware ~= true then
        local rawPlay = player.play
        player.play = function(self, ...)
          -- native video exposes totalTime/currentTime (duration is nil on this build). A finished
          -- video ignores play(): measured currentTime stuck at 6/6 after go_vplay. Pause, rewind and
          -- seek again after play so the counter really restarts.
          local total = (self.totalTime or self.duration) or 0
          local pos   = self.currentTime or 0
          if total > 0 and pos >= total - 0.3 then
            -- A finished native video ignores a bare play(); measured. pause -> seek(0) -> play is
            -- what actually restarts it: probe went 6/6 -> 0 -> 0.61 s after 600 ms. A trailing
            -- seek(0) (tried first) stops it again, which is why the earlier wrapper looked broken.
            self:pause()
            self:seek(0)
            return rawPlay(self, ...)
          end
          return rawPlay(self, ...)
        end
        player.rewindAware = true
      end
    end
  end
end
return baseVideo
