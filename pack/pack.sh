#!/bin/bash
set -e
/home/claude/local/build.sh >/dev/null
SRC=/home/claude/local/dist/StageFactory; P=/home/claude/pack; OUT=$P/out; VER=4.107.0; rm -rf $OUT $P/win $P/mac; mkdir -p $OUT $P/win
# ---------------- récepteur NDI : koffi (appel de la bibliothèque NDI installée sur l'ordinateur) et son binaire par plateforme. pack/* n'est pas dans git : on les reprend de npm s'ils manquent.
# (les quatre paquets en UNE commande : installés en deux fois, la seconde retirait koffi)
KS=$P/koffi-src; KV=3.3.8
if [ ! -d $KS/node_modules/koffi ] || [ ! -d $KS/node_modules/@koromix/koffi-win32-x64 ] || [ ! -d $KS/node_modules/@koromix/koffi-darwin-arm64 ] || [ ! -d $KS/node_modules/@koromix/koffi-darwin-x64 ]; then mkdir -p $KS; (cd $KS && { [ -f package.json ] || npm init -y >/dev/null; } && npm i --force --no-save koffi@$KV @koromix/koffi-win32-x64@$KV @koromix/koffi-darwin-x64@$KV @koromix/koffi-darwin-arm64@$KV >/dev/null 2>&1); fi
koffi(){ # $1 = dossier où poser node_modules, $2 = plateforme (win32-x64, darwin-arm64, darwin-x64)
  mkdir -p "$1/node_modules/@koromix"; cp -r $KS/node_modules/koffi "$1/node_modules/"; rm -rf "$1/node_modules/koffi/doc" "$1/node_modules/koffi/vendor"; find "$1/node_modules/koffi" \( -name "*.cc" -o -name "*.hh" -o -name "*.c" -o -name "*.h" -o -name "*.S" -o -name "*.asm" -o -name "*.inc" \) -delete; cp -r "$KS/node_modules/@koromix/koffi-$2" "$1/node_modules/@koromix/"; }
# ---------------- la fenêtre du logiciel : Electron (moteur d'affichage embarqué, plus besoin de Chrome ni d'Edge). pack/el-src n'est pas dans git : repris de npm.
EV=45.5.0; EL=$P/el-src
if [ ! -d $EL/node_modules/@electron/get ] || [ ! -d $EL/node_modules/resedit ]; then mkdir -p $EL; (cd $EL && { [ -f package.json ] || npm init -y >/dev/null; } && npm i electron@$EV @electron/get resedit pe-library >/dev/null 2>&1); fi
elzip(){ # $1 = plateforme (win32, darwin), $2 = processeur : rend le chemin du zip officiel d'Electron (gardé en cache)
  (cd $EL && node -e "require('@electron/get').downloadArtifact({version:'$EV',platform:'$1',arch:'$2',artifactName:'electron'}).then(f=>console.log(f)).catch(e=>{console.error(e.message);process.exit(1)})"); }
# ---------------- exécutables Node (pack/rt n'est pas dans git) : repris de npm s'ils manquent
NV=22.23.4; for pk in node-win-x64 $([ "$SF_ONLY" = win ] || echo node-bin-darwin-arm64 node-darwin-x64); do [ -d $P/rt/$pk-$NV/package ] || { mkdir -p $P/rt/$pk-$NV; (cd $P/rt/$pk-$NV && npm pack $pk@$NV >/dev/null 2>&1 && tar xzf $pk-$NV.tgz && rm $pk-$NV.tgz); }; done
# ---------------- Windows : installateur NSIS
cp -r $SRC/app $SRC/serveur.js $SRC/mcp.js $SRC/ndi.js $SRC/mvrx.js $SRC/migr.html $SRC/mcp-tools.json $P/win/; koffi $P/win win32-x64; cp $P/rt/node-win-x64-22.23.4/package/bin/node.exe $P/win/; cp $P/icon.ico $P/win/
cp $P/icon.png $P/win/
# fenêtre StageFactory : Electron dans win/coque, renommé, avec notre icône et notre nom ; l'application de la coque (main.js) dans resources/app
mkdir -p $P/win/coque; unzip -qo "$(elzip win32 x64)" -d $P/win/coque; mv $P/win/coque/electron.exe $P/win/coque/StageFactory.exe; rm -f $P/win/coque/resources/default_app.asar
find $P/win/coque/locales -name "*.pak" ! -name "fr.pak" ! -name "en-US.pak" -delete
mkdir -p $P/win/coque/resources/app; cp $SRC/coque/main.js $SRC/coque/preload.js $SRC/coque/package.json $P/win/coque/resources/app/
NODE_PATH=$EL/node_modules node /home/claude/tools/exe-icon.js $P/win/coque/StageFactory.exe $P/icon.ico $VER
cat > $P/win/LISEZMOI.txt <<'TXT'
STAGEFACTORY - ALPHA 1 (Windows)

Version d'essai sur invitation. Merci de ne pas la redistribuer. Les calculs de charge, de puissance
et de niveau sonore sont indicatifs.

POUR COMMENCER : menu Aide > Parcours d'essai. Huit petites missions, 45 minutes : c'est la prise en main.
UN PROBLEME ? menu Aide > Signaler un problème. Le logiciel prépare un fichier, que tu envoies toi-même
à la personne qui t'a invité. Rien ne part tout seul.

Lancer « StageFactory » depuis le Bureau ou le menu Démarrer.
L'application s'ouvre dans sa propre fenêtre : ni Chrome ni Edge ne sont nécessaires.
La passerelle DMX tourne en arrière-plan, sans fenêtre ; elle s'arrête quand tu fermes StageFactory.

Au premier lancement de cette version, StageFactory propose de reprendre le dernier projet, les dispositions
et les fiches GDTF que l'ancienne fenêtre (Chrome ou Edge) gardait en mémoire.

Si la fenêtre ne s'ouvre pas : menu Démarrer > StageFactory > « StageFactory (dans Chrome) » ouvre le logiciel
comme avant, dans Chrome ou Edge.

Au premier lancement, Windows demande d'autoriser « Node.js JavaScript Runtime » sur le réseau :
accepter (réseaux privés), sinon le DMX des consoles n'arrive pas.

DMX : menu Outils > DMX / réseau.
- Art-Net : port UDP 6454. L'univers Art-Net 0 correspond à l'univers 1 de l'application (réglable).
- sACN : port UDP 5568, univers 1 à 4 par défaut (réglable).
- Console sur le même PC (grandMA3 onPC, Titan, MadMapper) : préférer le sACN, ou l'Art-Net vers 127.0.0.1.

Le projet, les réglages, les fiches GDTF et les plans sont gardés dans Documents > StageFactory
(Fichier > Ouvrir le dossier de données), avec des sauvegardes datées du projet. Ctrl+S enregistre le projet
dans le sous-dossier « projets ». Pour changer d'ordinateur : copier ce dossier, ou Fichier > Exporter le projet (.json).
Désinstaller : Paramètres > Applications > StageFactory (le dossier Documents > StageFactory n'est pas effacé).
TXT
sed -i 's/$/\r/' $P/win/LISEZMOI.txt
cat > $P/onex.nsi <<NSI
Unicode true
SetCompressor /SOLID lzma
!include "MUI2.nsh"
Name "StageFactory"
OutFile "$OUT/StageFactory-Installation-Windows.exe"
InstallDir "\$LOCALAPPDATA\\Programs\\OnexPreviz"
InstallDirRegKey HKCU "Software\\OnexPreviz" "InstallDir"
RequestExecutionLevel user
!define MUI_ICON "$P/icon.ico"
!define MUI_UNICON "$P/icon.ico"
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Lancer StageFactory"
!define MUI_FINISHPAGE_RUN_FUNCTION Lancer
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "French"
VIProductVersion "$VER.0"
VIAddVersionKey /LANG=1036 "ProductName" "StageFactory"
VIAddVersionKey /LANG=1036 "FileDescription" "StageFactory - installation"
VIAddVersionKey /LANG=1036 "FileVersion" "$VER"
VIAddVersionKey /LANG=1036 "LegalCopyright" "Benjamin Ducrot"
Function Lancer
  SetOutPath "\$INSTDIR"
  Exec '"\$INSTDIR\\coque\\StageFactory.exe"'
FunctionEnd
Section "StageFactory"
  ; ferme une version encore ouverte (sinon node.exe est verrouille et ne peut pas etre remplace)
  DetailPrint "Fermeture de StageFactory s'il est ouvert..."
  nsExec::Exec \`powershell -NoProfile -WindowStyle Hidden -Command "Get-Process node,StageFactory -ErrorAction SilentlyContinue | Where-Object { \$\$_.Path -like '*OnexPreviz*' } | Stop-Process -Force"\`
  Pop \$0
  Sleep 1200
  ; node.exe peut rester verrouille par le connecteur Claude, qui le relance aussitot : on renomme l'ancien (Windows l'autorise meme en cours d'execution) et on pose le nouveau a cote
  Delete "\$INSTDIR\\node.old*.exe"
  IfFileExists "\$INSTDIR\\node.exe" 0 +4
  System::Call 'kernel32::GetTickCount()i.r1'
  Rename "\$INSTDIR\\node.exe" "\$INSTDIR\\node.old\$1.exe"
  ; pas de /REBOOTOK : il faisait demander un redemarrage de Windows a chaque installation. Le fichier renomme est efface a l'installation suivante (Delete node.old*.exe ci-dessus)
  Delete "\$INSTDIR\\node.old\$1.exe"
  SetOutPath "\$INSTDIR"
  RMDir /r "\$INSTDIR\\app"
  RMDir /r "\$INSTDIR\\node_modules"
  RMDir /r "\$INSTDIR\\coque"
  File /r "$P/win/*.*"
  WriteUninstaller "\$INSTDIR\\Desinstaller.exe"
  ; raccourcis de l'ancien nom (Onex Previz) retires : le dossier d'installation et le registre gardent leur nom, pour une mise a jour en place
  Delete "\$DESKTOP\\Onex Previz.lnk"
  RMDir /r "\$SMPROGRAMS\\Onex Previz"
  CreateDirectory "\$SMPROGRAMS\\StageFactory"
  CreateShortCut "\$SMPROGRAMS\\StageFactory\\StageFactory.lnk" "\$INSTDIR\\coque\\StageFactory.exe" "" "\$INSTDIR\\icon.ico" 0
  ; secours : l'ancienne façon (fenêtre Chrome ou Edge), si la fenêtre StageFactory ne démarrait pas sur un poste
  CreateShortCut "\$SMPROGRAMS\\StageFactory\\StageFactory (dans Chrome).lnk" "\$INSTDIR\\node.exe" "serveur.js --app" "\$INSTDIR\\icon.ico" 0 SW_SHOWMINIMIZED
  CreateShortCut "\$SMPROGRAMS\\StageFactory\\Lisez-moi.lnk" "\$INSTDIR\\LISEZMOI.txt"
  CreateShortCut "\$DESKTOP\\StageFactory.lnk" "\$INSTDIR\\coque\\StageFactory.exe" "" "\$INSTDIR\\icon.ico" 0
  WriteRegStr HKCU "Software\\OnexPreviz" "InstallDir" "\$INSTDIR"
  ; 4.79 : un double-clic sur un projet .sfproj ouvre StageFactory (association pour cet utilisateur seulement)
  WriteRegStr HKCU "Software\\Classes\\.sfproj" "" "StageFactory.Projet"
  WriteRegStr HKCU "Software\\Classes\\StageFactory.Projet" "" "Projet StageFactory"
  WriteRegStr HKCU "Software\\Classes\\StageFactory.Projet\\DefaultIcon" "" "\$INSTDIR\\icon.ico"
  WriteRegStr HKCU "Software\\Classes\\StageFactory.Projet\\shell\\open\\command" "" '"\$INSTDIR\\coque\\StageFactory.exe" "%1"'
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, i 0, i 0)'
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\OnexPreviz" "DisplayName" "StageFactory"
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\OnexPreviz" "DisplayVersion" "$VER"
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\OnexPreviz" "Publisher" "Benjamin Ducrot"
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\OnexPreviz" "DisplayIcon" "\$INSTDIR\\icon.ico"
  WriteRegStr HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\OnexPreviz" "UninstallString" '"\$INSTDIR\\Desinstaller.exe"'
  WriteRegDWORD HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\OnexPreviz" "NoModify" 1
  WriteRegDWORD HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\OnexPreviz" "NoRepair" 1
SectionEnd
Section "Uninstall"
  ; ferme une version encore ouverte (sinon node.exe est verrouille et ne peut pas etre remplace)
  DetailPrint "Fermeture de StageFactory s'il est ouvert..."
  nsExec::Exec \`powershell -NoProfile -WindowStyle Hidden -Command "Get-Process node,StageFactory -ErrorAction SilentlyContinue | Where-Object { \$\$_.Path -like '*OnexPreviz*' } | Stop-Process -Force"\`
  Pop \$0
  Sleep 1200
  Delete "\$DESKTOP\\StageFactory.lnk"
  RMDir /r "\$SMPROGRAMS\\StageFactory"
  RMDir /r "\$INSTDIR"
  DeleteRegKey HKCU "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\OnexPreviz"
  DeleteRegKey HKCU "Software\\OnexPreviz"
  DeleteRegKey HKCU "Software\\Classes\\StageFactory.Projet"
  DeleteRegValue HKCU "Software\\Classes\\.sfproj" ""
SectionEnd
NSI
# NSIS : celui rangé dans pack/nsis s'il y est, sinon celui du système (apt-get install nsis)
if [ -x $P/nsis/linux/makensis ]; then NSISDIR=$P/nsis $P/nsis/linux/makensis -V2 $P/onex.nsi; else makensis -V2 $P/onex.nsi; fi
[ "$SF_ONLY" = win ] && { ls -la $OUT; exit 0; }          # SF_ONLY=win : seulement l'installeur Windows
# ---------------- Mac : application dans un zip, une par type de processeur
mac(){ # $1 = nom, $2 = binaire node
  local A="$P/mac/$1/StageFactory.app"; mkdir -p "$A/Contents/MacOS" "$A/Contents/Resources"
  cp -r $SRC/app $SRC/serveur.js $SRC/mcp.js $SRC/ndi.js $SRC/mvrx.js $SRC/migr.html $SRC/mcp-tools.json "$A/Contents/Resources/"; koffi "$A/Contents/Resources" "$3"; cp "$2" "$A/Contents/Resources/node"; chmod +x "$A/Contents/Resources/node"; cp $P/icon.icns $P/icon.png "$A/Contents/Resources/"
  # fenêtre StageFactory : l'Electron officiel, posé TEL QUEL (sa signature reste valide, indispensable sur Apple Silicon) ; notre application de coque est à côté et lui est passée en argument
  mkdir -p "$A/Contents/Resources/coque"; cp $SRC/coque/main.js $SRC/coque/preload.js $SRC/coque/package.json "$A/Contents/Resources/coque/"; unzip -qo "$(elzip darwin ${3#darwin-})" -d "$A/Contents/Resources/el"; mv "$A/Contents/Resources/el/Electron.app" "$A/Contents/Resources/Electron.app"; rm -rf "$A/Contents/Resources/el"
  cat > "$A/Contents/Info.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>StageFactory</string>
  <key>CFBundleDisplayName</key><string>StageFactory</string>
  <key>CFBundleIdentifier</key><string>ch.benjaminducrot.onexpreviz</string>
  <key>CFBundleVersion</key><string>$VER</string>
  <key>CFBundleShortVersionString</key><string>$VER</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleExecutable</key><string>onex</string>
  <key>CFBundleIconFile</key><string>icon</string>
  <key>LSMinimumSystemVersion</key><string>11.0</string>
  <key>LSUIElement</key><true/>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSLocalNetworkUsageDescription</key><string>StageFactory reçoit le DMX (Art-Net, sACN) envoyé par les consoles lumière du réseau, et les sources vidéo NDI.</string>
</dict></plist>
PL
  cat > "$A/Contents/MacOS/onex" <<'SH'
#!/bin/bash
# Lance le serveur local et la passerelle DMX ; il s'arrête quand la fenêtre de l'application est fermée.
R="$(cd "$(dirname "$0")/../Resources" && pwd)"
mkdir -p "$HOME/Library/Logs"
L="$HOME/Library/Logs/OnexPreviz.log"; SRC="$R/Electron.app"; WANT="@VER@-@EV@"
DST="$HOME/Library/Application Support/StageFactory/Fenetre/StageFactory.app"
cd "$R" || exit 1
# La fenêtre du logiciel est l'Electron officiel, livré tel quel dans ce paquet (signature d'origine intacte).
# Pour qu'elle s'appelle « StageFactory » dans le Dock et la barre des menus, avec notre icône, il faut changer son Info.plist,
# ce qui casse sa signature : on travaille donc sur une COPIE, dans le dossier de l'utilisateur, re-signée sur ce Mac par l'outil
# du système (codesign, signature locale « ad hoc », sans certificat). Refait à chaque nouvelle version. Au moindre échec : l'Electron d'origine.
pset(){ /usr/libexec/PlistBuddy -c "Set :$1 $2" "$3" 2>/dev/null || /usr/libexec/PlistBuddy -c "Add :$1 string $2" "$3"; }
prep(){
  [ -x /usr/bin/codesign ] && [ -x /usr/libexec/PlistBuddy ] || return 1
  rm -rf "$DST"; mkdir -p "$(dirname "$DST")" || return 1
  cp -cR "$SRC" "$DST" 2>/dev/null || { rm -rf "$DST"; cp -R "$SRC" "$DST" || return 1; }
  local P="$DST/Contents/Info.plist"
  pset CFBundleName StageFactory "$P" && pset CFBundleDisplayName StageFactory "$P" && pset CFBundleIdentifier ch.benjaminducrot.stagefactory "$P" || return 1
  cp "$R/icon.icns" "$DST/Contents/Resources/electron.icns" || return 1
  echo "$WANT" > "$DST/Contents/Resources/sf-version"
  /usr/bin/codesign --force --deep --sign - "$DST" >> "$L" 2>&1 || return 1
  /usr/bin/codesign --verify --deep "$DST" >> "$L" 2>&1 || return 1
}
run(){ # $1 = application Electron à lancer ; rend 0 si elle a tourné (fermée normalement, ou arrêtée après plus de 8 s), 1 si elle n'a pas démarré
  [ -x "$1/Contents/MacOS/Electron" ] || return 1
  local T0=$(date +%s); SF_ROOT="$R" "$1/Contents/MacOS/Electron" "$R/coque" >> "$L" 2>&1; local RC=$?
  [ $RC -eq 0 ] && return 0; [ $(( $(date +%s) - T0 )) -ge 8 ] && return 0
  echo "$(date) : $1 n'a pas démarré (code $RC)" >> "$L"; return 1
}
if [ -z "$SF_CHROME" ]; then          # SF_CHROME=1 : forcer l'ancienne façon (fenêtre Chrome ou Edge)
  KO="$(dirname "$DST")/echec"          # une préparation ratée pour cette version n'est pas retentée à chaque lancement (elle copie 250 Mo)
  if [ "$(cat "$DST/Contents/Resources/sf-version" 2>/dev/null)" != "$WANT" ] && [ "$(cat "$KO" 2>/dev/null)" != "$WANT" ]; then echo "$(date) : préparation de la fenêtre StageFactory ($WANT)" >> "$L"; prep || { echo "$(date) : préparation impossible, fenêtre d'origine (nommée Electron)" >> "$L"; rm -rf "$DST"; mkdir -p "$(dirname "$DST")" && echo "$WANT" > "$KO"; }; fi
  [ "$(cat "$DST/Contents/Resources/sf-version" 2>/dev/null)" = "$WANT" ] && run "$DST" && exit 0
  [ -d "$DST" ] && { echo "$(date) : copie signée retirée" >> "$L"; rm -rf "$DST"; echo "$WANT" > "$KO"; }
  run "$SRC" && exit 0
  echo "$(date) : ouverture dans le navigateur" >> "$L"
fi
exec ./node serveur.js --app >> "$L" 2>&1
SH
  sed -i "s/@VER@/$VER/; s/@EV@/$EV/" "$A/Contents/MacOS/onex"
  chmod +x "$A/Contents/MacOS/onex"
  cat > "$P/mac/$1/LISEZMOI.txt" <<'TXT'
STAGEFACTORY — ALPHA 1 (Mac)

Version d'essai sur invitation. Merci de ne pas la redistribuer. Les calculs de charge, de puissance
et de niveau sonore sont indicatifs.

POUR COMMENCER : menu Aide > Parcours d'essai. Huit petites missions, 45 minutes : c'est la prise en main.
UN PROBLÈME ? menu Aide > Signaler un problème. Le logiciel prépare un fichier, que tu envoies toi-même
à la personne qui t'a invité. Rien ne part tout seul.

1. Glisser « StageFactory » dans le dossier Applications.
2. Premier lancement : clic droit sur l'application > Ouvrir, puis confirmer.
   Sur macOS 15 ou plus récent : Réglages Système > Confidentialité et sécurité > « Ouvrir quand même ».
   Si macOS dit que l'application est endommagée, ouvrir le Terminal et coller :
   xattr -dr com.apple.quarantine "/Applications/StageFactory.app"
3. L'application s'ouvre dans sa propre fenêtre : ni Chrome ni Edge ne sont nécessaires.
   Au premier lancement de chaque version, StageFactory prépare sa fenêtre (quelques secondes) : il copie son moteur
   d'affichage dans ~/Library/Application Support/StageFactory/Fenetre, lui donne son nom et son icône, et le signe
   sur ce Mac avec l'outil du système (codesign). Si cela échoue, la fenêtre s'ouvre quand même, sous le nom « Electron ».
   La passerelle DMX tourne en arrière-plan et s'arrête quand la fenêtre est fermée.
   Au premier lancement, StageFactory propose de reprendre ce que l'ancienne fenêtre Chrome gardait en mémoire.
   Si la fenêtre ne s'ouvre pas, le logiciel s'ouvre comme avant, dans Chrome ou Edge.
4. Accepter la demande d'accès au réseau local, sinon le DMX des consoles n'arrive pas.

DMX : menu Outils > DMX / réseau.
- Art-Net : port UDP 6454. L'univers Art-Net 0 correspond à l'univers 1 de l'application (réglable).
- sACN : port UDP 5568, univers 1 à 4 par défaut (réglable).
- Console sur le même Mac (grandMA3 onPC, MadMapper) : préférer le sACN, ou l'Art-Net vers 127.0.0.1.

Le projet, les réglages, les fiches GDTF et les plans sont gardés dans Documents > StageFactory
(Fichier > Ouvrir le dossier de données), avec des sauvegardes datées. Cmd+S enregistre le projet dans « projets ».
Journal en cas de souci : ~/Library/Logs/OnexPreviz.log
TXT
  (cd "$P/mac/$1" && zip -qry "$OUT/StageFactory-$1.zip" "StageFactory.app" LISEZMOI.txt)
}
mac Mac-Apple-Silicon $P/rt/node-bin-darwin-arm64-22.23.4/package/bin/node darwin-arm64
mac Mac-Intel $P/rt/node-darwin-x64-22.23.4/package/bin/node darwin-x64
ls -la $OUT | cut -c24-
