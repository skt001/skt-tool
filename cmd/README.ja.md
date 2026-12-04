# Unix 風 CMD 環境

[English README](README.md)

`unixlikecmd.bat` は、Unix 風のコマンド別名を追加した Windows のコマンドプロンプトを起動します。Linux シェルではなく CMD です。

## 起動方法

[`unixlikecmd.bat`](unixlikecmd.bat) をデスクトップにコピーしてダブルクリックします。ユーザープロファイルのフォルダーから起動します。終了するときは `exit` を入力するか、ウィンドウを閉じます。

BAT は起動したセッション内の PATH に、次のフォルダーを追加します。

- `%USERPROFILE%\.local\bin`：uv などの個人用実行ファイル
- `%ProgramFiles%\Git\cmd` と `%LOCALAPPDATA%\Programs\Git\cmd`：Git for Windows の標準的なインストール先

PATH の追加だけではツールはインストールされません。別の場所にインストールしたツールは、必要に応じて PATH を設定してください。
フォルダーは上記の順に既存の PATH の先頭へ追加されます。個人用実行ファイル、システム全体用 Git、ユーザー用 Git の順です。Git が複数ある場合は `where git` で候補を確認できます。

## コマンド

| 別名 | 対応する CMD コマンド |
|---|---|
| `ls`、`ll`、`la` | `dir`（表示オプションが異なります） |
| `cat`、`cp`、`mv`、`rm` | `type`、`copy`、`move`、`del` |
| `grep`、`which` | `findstr`、`where` |
| `pwd`、`clear` | `cd`、`cls` |
| `history`、`aliases` | DOSKEY のコマンド履歴やマクロを表示 |
| `..`、`...`、`....` | 1、2、3 階層上へ移動 |
| `home` | ユーザープロファイルへ移動 |

これらは Unix のプログラムではなく DOSKEY マクロです。オプションや動作は対応する Windows コマンドに従います。例えば `rm` は `del` なので、フォルダーではなくファイルを削除し、`rm -rf` のような Unix のオプションは使えません。`cp` や `grep` も Unix のコマンドではなく `copy` や `findstr` に従います。

DOSKEY マクロは対話操作向けで、バッチファイル内やパイプの右側のコマンドとしては使えません。例えば `echo hello | grep hello` ではなく、`echo hello | findstr hello` を使います。

## オプション：uv

[uv](https://docs.astral.sh/uv/) は Python のバージョン、環境、パッケージを管理するツールです。導入するには、CMD ウィンドウに次を貼り付けて実行します。

```bat
powershell -ExecutionPolicy Bypass -Command "$env:UV_INSTALL_DIR = Join-Path $env:USERPROFILE '.local\bin'; $env:UV_NO_MODIFY_PATH = '1'; irm https://astral.sh/uv/install.ps1 | iex"
```

PowerShell で[公式インストーラー](https://docs.astral.sh/uv/getting-started/installation/)を実行し、uv を `.local\bin` に導入します。インストーラーによる PATH の変更は無効にしています。インターネット上のスクリプトをダウンロードして実行するため、必要に応じて先に公式手順を確認してください。

導入の確認と Python の実行例：

```bat
uv --version
uv run python --version
```

必要に応じて uv が Python をダウンロードします。キャッシュや uv 管理下の Python は `.local\bin` とは別の場所に保存されます。

## オプション：Git

[Git for Windows のインストーラー](https://git-scm.com/install/windows)をダウンロードして実行し、標準的な場所にインストールします。その後 BAT を起動して確認します。

```bat
git --version
```

Git リポジトリ内では `git status` で作業ツリーの状態を確認できます。独自の場所にインストールした場合は、その中の `cmd` フォルダーを別途 PATH に追加してください。
