# Unix-like CMD environment

[日本語版はこちら](README.ja.md)

`unixlikecmd.bat` starts Windows Command Prompt with a few Unix-style command aliases. It is still CMD, not a Linux shell.

## Starting

Copy [`unixlikecmd.bat`](unixlikecmd.bat) to your desktop and double-click it. The window starts in your user profile directory. Type `exit` or close the window when finished.

The batch file adds these directories to the PATH for the launched session only:

- `%USERPROFILE%\.local\bin` for personal executables, including uv.
- `%ProgramFiles%\Git\cmd` and `%LOCALAPPDATA%\Programs\Git\cmd` for standard Git for Windows installations.

These PATH entries do not install the tools. Tools installed elsewhere need their own PATH configuration.
The directories are prepended in the order shown: personal executables first, then system-wide Git, then per-user Git, followed by the existing PATH. If multiple Git versions are installed, use `where git` to inspect the matches.

## Commands

| Alias | CMD command |
|---|---|
| `ls`, `ll`, `la` | `dir`, with different display options |
| `cat`, `cp`, `mv`, `rm` | `type`, `copy`, `move`, `del` |
| `grep`, `which` | `findstr`, `where` |
| `pwd`, `clear` | `cd`, `cls` |
| `history`, `aliases` | Show DOSKEY command history or macros |
| `..`, `...`, `....` | Move up one, two, or three directories |
| `home` | Go to the user profile directory |

These are DOSKEY macros, not Unix programs: options and behavior follow the corresponding Windows commands. For example, `rm` uses `del`, which deletes files rather than directories; Unix options such as `rm -rf` do not apply. Likewise, `cp` and `grep` use `copy` and `findstr`, not their Unix equivalents.

DOSKEY macros are intended for interactive use and do not work as commands in batch files or on the right-hand side of a pipe. For example, use `echo hello | findstr hello`, not `echo hello | grep hello`.

## Optional: uv

[uv](https://docs.astral.sh/uv/) manages Python versions, environments, and packages. To install it, paste this command into the CMD window:

```bat
powershell -ExecutionPolicy Bypass -Command "$env:UV_INSTALL_DIR = Join-Path $env:USERPROFILE '.local\bin'; $env:UV_NO_MODIFY_PATH = '1'; irm https://astral.sh/uv/install.ps1 | iex"
```

This runs the [official installer](https://docs.astral.sh/uv/getting-started/installation/) with PowerShell, installs uv into `.local\bin`, and disables the installer's PATH modification. It downloads and executes a script from the internet; inspect the official instructions before running it if desired.

Check the installation and run Python:

```bat
uv --version
uv run python --version
```

uv may download Python if needed. Its cache and managed Python installations are stored separately from `.local\bin`.

## Optional: Git

Download and run the [Git for Windows installer](https://git-scm.com/install/windows), using a standard installation location. Then open the BAT and verify:

```bat
git --version
```

Inside a Git repository, `git status` shows its working-tree status. If Git was installed to a custom location, add its `cmd` directory to PATH separately.
