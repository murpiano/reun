# REUN в терминале

Терминальная версия исправляет текст уже набранной команды **до нажатия Enter**. Она работает отдельно от значка REUN в трее и не использует буфер обмена. Нужен Python 3; пакеты из `requirements.txt` для терминала не нужны.

Графическое приложение для Windows по умолчанию использует **Ctrl+Shift+Space**. В терминале ниже назначены другие клавиши: глобальное сочетание графического приложения может перехватить терминал раньше оболочки.

## Ubuntu и WSL: Bash

В терминале Ubuntu установите Git и Python 3, если их ещё нет, и скачайте репозиторий:

```bash
sudo apt update
sudo apt install git python3
git clone https://github.com/murpiano/reun.git "$HOME/reun"
python3 "$HOME/reun/reun_cli.py" ghbdtn
```

Последняя команда должна вывести `привет`. В WSL выполняйте эти команды **внутри Ubuntu**, а не в PowerShell. Установщик `REUN-Setup.exe` для терминальной версии не нужен.

Чтобы исправлять текущую строку по нажатию клавиш, добавьте **один раз** в конец `~/.bashrc`:

```bash
_reun_line() {
    local converted
    converted=$(printf '%s' "$READLINE_LINE" | python3 "$HOME/reun/reun_cli.py") || return
    READLINE_LINE=$converted
    READLINE_POINT=${#READLINE_LINE}
}
bind -x '"\C-x\C-w": _reun_line'
```

Откройте новый терминал или выполните `source ~/.bashrc`. Наберите `ghbdtn` и нажмите **Ctrl+X, затем Ctrl+W**: до выполнения команды строка станет `привет`. То же работает в Bash внутри WSL и в обычной Ubuntu.

## Ubuntu и WSL: Zsh

Установите и проверьте утилиту командами из раздела выше. Вместо блока для Bash добавьте **один раз** в конец `~/.zshrc`:

```zsh
_reun_line() {
    BUFFER=$(printf '%s' "$BUFFER" | python3 "$HOME/reun/reun_cli.py") || return
    CURSOR=${#BUFFER}
}
zle -N _reun_line
bindkey '^X^W' _reun_line
```

Откройте новый терминал или выполните `source ~/.zshrc`. Наберите `ghbdtn` и нажмите **Ctrl+X, затем Ctrl+W**.

## Windows Terminal: PowerShell

Установите [Python 3](https://www.python.org/downloads/windows/) и [Git for Windows](https://git-scm.com/download/win). В PowerShell проверьте Python и скачайте репозиторий:

```powershell
py -3 --version
git clone https://github.com/murpiano/reun.git (Join-Path $HOME 'reun')
py -3 (Join-Path $HOME 'reun\reun_cli.py') ghbdtn
```

Последняя команда должна вывести `привет`. Чтобы исправлять текущую строку, создайте каталог профиля, если его нет, и откройте профиль PowerShell:

```powershell
New-Item -ItemType Directory -Force (Split-Path -Parent $PROFILE) | Out-Null
notepad $PROFILE
```

Добавьте в профиль **один раз**:

```powershell
$global:REUN_CLI = Join-Path $HOME 'reun\reun_cli.py'
Set-PSReadLineKeyHandler -Chord 'Alt+Shift+R' -ScriptBlock {
    $line = $null
    $cursor = 0
    [Microsoft.PowerShell.PSConsoleReadLine]::GetBufferState([ref]$line, [ref]$cursor)
    $convertedJson = & py -3 $global:REUN_CLI --json $line
    if ($LASTEXITCODE -eq 0) {
        $converted = ConvertFrom-Json -InputObject $convertedJson
        [Microsoft.PowerShell.PSConsoleReadLine]::Replace(0, $line.Length, [string]$converted)
    }
}
```

Откройте новый PowerShell. Наберите `ghbdtn` и нажмите **Alt+Shift+R**. Команда изменится до её выполнения. Это отдельная клавиша для терминала; **Ctrl+Shift+Space** остаётся сочетанием графического REUN.

## Без привязки клавиш

Утилита также принимает аргумент или текст из стандартного ввода:

```bash
python3 "$HOME/reun/reun_cli.py" ghbdtn
printf '%s' 'руддщ' | python3 "$HOME/reun/reun_cli.py"
```

Для обновления перейдите в каталог `$HOME/reun` и выполните `git pull`. Утилита меняет только переданный текст или строку ввода оболочки; вывод уже запущенной программы она не редактирует.
