-- Run with: nvim --clean --headless --cmd "set rtp^=." -l tests/colors.lua
local function page()
	return ("#%06x"):format(vim.api.nvim_get_hl(0, { name = "Normal" }).bg)
end

local pages = {}
for _, accent in ipairs({ "cobalt", "copper", "garnet", "malachite" }) do
	for _, mode in ipairs({ "light", "dark" }) do
		local name = ("knurl-%s-%s"):format(accent, mode)
		vim.cmd.colorscheme(name)
		assert(vim.g.colors_name == name, name .. " did not keep its name")
		assert(vim.o.background == mode, name .. " did not set the background")
		pages[mode] = page()
	end

	-- Without a mode in its name, the theme follows 'background'.
	vim.cmd.colorscheme("knurl-" .. accent)
	for _, mode in ipairs({ "light", "dark", "light" }) do
		vim.o.background = mode
		assert(vim.g.colors_name == "knurl-" .. accent, accent .. " lost its name")
		assert(page() == pages[mode], accent .. " did not follow " .. mode)
	end
end

assert(pages.light ~= pages.dark, "light and dark are the same")
print("All Knurl color schemes load.\n")
