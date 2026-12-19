local M = {}

function M:peek(job)
  local result = Command("term-preview"):arg({ "office", tostring(job.file.path) }):output()
  if not result or result.stdout == "" then
    return require("empty").msg(job, "Install term-preview on PATH")
  end
  local options = { ansi = false, tab_size = 2, width = math.max(job.area.w, 1), wrap = ui.Wrap.YES }
  local lines = ui.lines(result.stdout, options)
  local bound = math.max(0, #lines - job.area.h)
  if job.skip > bound then
    return ya.emit("peek", { bound, only_if = job.file.url, upper_bound = true })
  end
  local page = {}
  for i = job.skip + 1, math.min(job.skip + job.area.h, #lines) do
    page[#page + 1] = lines[i]
  end
  ya.preview_widget(job, ui.Text(page):area(job.area))
end

function M:seek(job) require("code"):seek(job) end

return M
