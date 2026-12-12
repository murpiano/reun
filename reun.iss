[Setup]
#ifdef Win7Arch
MinVersion=6.1sp1
#if Win7Arch == "x64"
ArchitecturesAllowed=x64compatible
#else
ArchitecturesAllowed=x86compatible
#endif
#endif
#ifdef Modern
MinVersion=10.0
ArchitecturesAllowed=x64compatible
#endif
AppName=REUN
AppVersion={#AppVersion}
AppPublisher=murpiano
AppPublisherURL=https://github.com/murpiano/reun
AppSupportURL=https://github.com/murpiano/reun/issues
DefaultDirName={autopf}\REUN
DefaultGroupName=REUN
OutputDir=dist
#ifdef Win7Arch
OutputBaseFilename=REUN-Win7-SP1-{#Win7Arch}-Setup
#else
#ifdef Modern
OutputBaseFilename=REUN-Win10-11-x64-Setup
#else
OutputBaseFilename=REUN-Setup
#endif
#endif
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\icon.ico
WizardImageFile=wizard_large.bmp
WizardSmallImageFile=wizard_small.bmp
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DisableProgramGroupPage=yes
DisableWelcomePage=no
AppMutex=REUNSingleInstance

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; GroupDescription: "Дополнительно:"
Name: "startup"; Description: "Запускать REUN вместе с Windows"; GroupDescription: "Параметры:"

[Files]
; Сборка onedir: рядом с exe лежит папка _internal с интерпретатором и данными.
Source: "dist\REUN\*"; DestDir: "{app}"; \
  Flags: ignoreversion recursesubdirs createallsubdirs
Source: "icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\REUN"; Filename: "{app}\REUN.exe"; IconFilename: "{app}\icon.ico"
Name: "{group}\Удалить REUN"; Filename: "{uninstallexe}"
Name: "{commondesktop}\REUN"; Filename: "{app}\REUN.exe"; IconFilename: "{app}\icon.ico"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "SOFTWARE\Microsoft\Windows\CurrentVersion\Run"; \
  ValueType: string; ValueName: "REUN"; \
  ValueData: """{app}\REUN.exe"""; \
  Flags: uninsdeletevalue; Tasks: startup
; Автозапуск прежнего имени поднимал бы вторую, старую копию параллельно.
Root: HKCU; Subkey: "SOFTWARE\Microsoft\Windows\CurrentVersion\Run"; \
  ValueType: none; ValueName: "KeyFlip"; Flags: deletevalue
Root: HKCU; Subkey: "SOFTWARE\Microsoft\Windows\CurrentVersion\Run"; \
  ValueType: none; ValueName: "CatFlip"; Flags: deletevalue

[UninstallRun]
Filename: "{cmd}"; Parameters: "/c taskkill /f /im REUN.exe"; Flags: runhidden

[UninstallDelete]
Type: filesandordirs; Name: "{app}\_internal"
Type: dirifempty; Name: "{app}"

[Run]
; runasoriginaluser: при установке с повышением без этого флага приложение
; наследует права администратора — тогда настройки и автозапуск уходят в
; профиль админа, а глобальный хоткей не доходит до обычных приложений.
Filename: "{app}\REUN.exe"; \
  Description: "Запустить REUN"; \
  Flags: nowait postinstall skipifsilent runasoriginaluser

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  ResultCode: Integer;
begin
  { Обновление поверх работающей копии: файл занят, а запущенная из [Run]
    новая копия конфликтовала бы с живой старой. }
  Exec(ExpandConstant('{cmd}'), '/c taskkill /f /im REUN.exe', '',
       SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Exec(ExpandConstant('{cmd}'), '/c taskkill /f /im keyFlip.exe', '',
       SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Exec(ExpandConstant('{cmd}'), '/c taskkill /f /im catFlip.exe', '',
       SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Result := '';
end;
