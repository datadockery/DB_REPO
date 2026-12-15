# Mise Cheat Sheet

mise (pronounced "meez") manages dev tools, environment variables, and tasks from one `mise.toml` file.

## Setup

- `mise activate` : add to your shell config (e.g. `eval "$(mise activate zsh)"`) so tools are on PATH automatically
- `mise doctor` : check your install, shell activation, and config
- `mise self-update` : update mise itself
- `mise --version` : show the version

## Tools

- `mise use node@24` : install a tool and write it to the local `mise.toml`
- `mise use -g python@3.13` : same, but in the global config (`~/.config/mise/config.toml`)
- `mise install` : install everything listed in the config
- `mise ls` : list installed tools and versions
- `mise ls-remote node` : list versions available to install
- `mise outdated` : check tools that have newer versions
- `mise upgrade` : upgrade outdated tools
- `mise unuse node` : remove a tool from the config
- `mise search <name>` : search the tool registry
- `mise exec node@20 -- node -v` : run a command with a specific tool version, without changing config

## Environment variables

- `mise set KEY=value` : add an env var to `mise.toml`
- `mise env` : print resolved env vars and PATH changes
- `mise.<ENV>.toml` : environment-specific config, loaded with `-E <ENV>` or `MISE_ENV`

## Tasks

- `mise tasks add build -- npm run build` : create a task
- `mise tasks ls` : list tasks
- `mise run build` : run a task
- `mise run test build` : run several tasks
- `mise watch build` : rerun a task when files change
- `mise tasks deps` : show the task dependency graph
- `mise tasks info build` : details about one task

## Config

- `mise config ls` : show the config files in use, lowest to highest precedence
- `mise config set <key> <value>` : set a value in a mise TOML file
- `mise settings` : view or change mise settings

## Example mise.toml

```toml
[tools]
python = "3.13"
uv = "latest"
node = "24"

[env]
NODE_ENV = "development"
_.file = ".env"
_.path = "./node_modules/.bin"

[tasks.setup]
description = "Install dependencies"
run = "uv sync"

[tasks.test]
description = "Run the tests"
depends = ["setup"]
run = "uv run pytest"
```

## Config file locations

mise walks up the directory tree and merges everything it finds. More specific files override broader ones:

1. `~/.config/mise/config.toml` : global defaults
2. `~/work/mise.toml` : parent-folder settings
3. `~/work/project/mise.toml` : project overrides

## Handy flags

- `-C <dir>` : run as if started in another directory
- `-E <env>` : load `mise.<env>.toml`
- `-n` : dry run
- `-j <n>` : number of parallel task jobs
- `--no-env` : skip loading env vars from config

## Tips

- Commit `mise.toml` so teammates and CI get identical setups.
- Pair mise with uv: mise pins Python and uv, uv manages Python dependencies.
- If something seems off, start with `mise doctor` and `mise config ls`.

