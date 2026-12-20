# Knurl for Neovim

Mid-century modernism for the working desk. A theme for [Neovim](https://neovim.io), in light and dark.

<a href="https://knurl-theme.github.io">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/poster-dark.webp">
    <img src="docs/screenshots/poster-light.webp" alt="Neovim in Knurl Poster">
  </picture>
</a>

## Install

With [lazy.nvim](https://lazy.folke.io):

```lua
{
	"knurl-theme/neovim",
	name = "knurl",
	lazy = false,
	priority = 1000,
	config = function()
		vim.cmd.colorscheme("knurl-poster")
	end,
}
```

Or with Neovim's own package manager, in 0.12 or later:

```lua
vim.pack.add({ { src = "https://github.com/knurl-theme/neovim", name = "knurl" } })
vim.cmd.colorscheme("knurl-poster")
```

## Themes

`knurl-poster`, `knurl-brass`, `knurl-enamel` and `knurl-patina`. Each one follows `'background'`, which Neovim sets from your terminal. To stay in one mode, add `-light` or `-dark`, as in `knurl-poster-dark`.

Each theme's main color is used for keywords, links and selection. Functions, types, strings and numbers each have a color of their own, with Tree-sitter or a language server. Comments, parameters and properties are gray.

Knurl needs Neovim 0.10 or later and a terminal with true color. It also comes for [Ghostty](https://github.com/knurl-theme/ghostty).

## Develop

Edit the files in `src` and run `python3 build.py`, which also checks the contrast. Then load every color scheme in Neovim:

```sh
nvim --clean --headless --cmd "set rtp^=." -l tests/colors.lua
```

The colors come from the [Knurl palette](https://github.com/knurl-theme/palette), so change them there. GitHub rebuilds the theme from the palette and publishes the release.

## License

[MIT](LICENSE)
