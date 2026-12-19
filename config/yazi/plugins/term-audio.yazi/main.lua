local M = {}

local function cover(job)
  local cache = ya.file_cache(job)
  if not cache then return end
  local pic = fs.cha(cache)
  if pic and pic.len > 0 then return cache end
  local status = Command("ffmpeg"):arg({
    "-v", "error", "-nostdin", "-protocol_whitelist", "file",
    "-format_whitelist", "aac,flac,mp3,ogg,mov,mp4,m4a,3gp,3g2,mj2,wav,aiff,asf,wv,ape",
    "-i", tostring(job.file.path), "-map", "disp:attached_pic", "-frames:v", "1",
    "-vf", "scale=800:800:force_original_aspect_ratio=decrease",
    "-f", "image2", "-c:v", "mjpeg", "-y", tostring(cache),
  }):stderr(Command.NULL):status()
  if status and status.success then return cache end
  local parent = job.file.url.parent
  if not parent then return end
  for _, name in ipairs({ "cover.jpg", "cover.png", "folder.jpg", "front.jpg", "Cover.jpg" }) do
    local candidate = parent:join(name)
    local info = fs.cha(candidate)
    if info and info.len > 0 then return candidate end
  end
end

function M:peek(job)
  local result = Command("term-preview"):arg({ "audio", tostring(job.file.path) }):output()
  if not result or result.stdout == "" then
    return require("empty").msg(job, "Install term-preview on PATH")
  end
  local lines = {}
  for text in result.stdout:gmatch("[^\n]+") do
    local color = #lines == 0 and "#a7d8b0" or "#c1bfb9"
    lines[#lines + 1] = ui.Line(text):fg(color)
  end
  local area = job.area
  local top = #lines + 1
  if area.h > top + 2 then
    local image = cover(job)
    if image then ya.image_show(image, area { y = area.y + top, h = area.h - top }) end
  end
  ya.preview_widget(job, ui.Text(lines):area(area { h = math.min(area.h, top) }))
end

function M:seek() end

return M
