<p align="left">
  <a href="README.md">English</a> |
  <a href="mt_README.md">Maltese</a>
</p>

<p align="center">
  <img src="assets/icons/bugsquadicon.png" alt="BugSqaudLauncher icon" width="112" height="112">
</p>

<h1 align="center">BugSqaudLauncher</h1>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/English-38424D?style=for-the-badge" alt="English"></a>
  <a href="mt_README.md"><img src="https://img.shields.io/badge/Malti-DEFD17?style=for-the-badge" alt="Malti"></a>
</p>

<p align="center">
  Spazju tax-xogħol fuq id-desktop biex tniedi logħob tal-PC, timmonitorja l-hardware, u torganizza d-dijanjostika tal-QA.
</p>

<p align="center">
  <a href="https://discord.gg/Gq9uW9FxNW"><img src="https://img.shields.io/badge/Discord-Join%20the%20community-5865F2?logo=discord&amp;logoColor=white" alt="Join the BugSquadLauncher Discord community"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&amp;logoColor=white" alt="Python 3.13 or newer">
  <img src="https://img.shields.io/badge/UI-PySide6%20%2B%20QML-41CD52?logo=qt&amp;logoColor=white" alt="PySide6 and QML">
  <img src="https://img.shields.io/badge/Dependencies-uv-DE5FE9?logo=uv&amp;logoColor=white" alt="Managed with uv">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-3176A6" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/python-ci.yml"><img src="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/python-ci.yml/badge.svg?branch=main" alt="Python CI status"></a>
  <a href="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/qml-validation.yml"><img src="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/qml-validation.yml/badge.svg?branch=main" alt="QML validation status"></a>
  <a href="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/security.yml"><img src="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/security.yml/badge.svg?branch=main" alt="Security workflow status"></a>
  <a href="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/cross-platform.yml"><img src="https://github.com/unclemelo/BugSqaudLauncher/actions/workflows/cross-platform.yml/badge.svg?branch=main" alt="Cross-platform CI status"></a>
</p>

## Karatteristiċi

- **Il-librerija tal-logħob:** Irreġistra fajls eżekutibbli jew importa logħob installat minn Steam u Epic, żid stampi tal-qoxra, oħloq profili tat-tnedija għal-logħob standalone, iftaħ il-logħob permezz tal-launchers tagħhom, u żomm rekord tal-process IDs, tas-sessjonijiet u tal-ħin tal-logħob.
- **Id-dashboard:** Ara l-prestazzjoni tas-sistema u erġa' lura għall-aħħar logħba li lgħabt.
- **Il-hardware:** Ara l-użu, it-temperatura, il-clock u l-memorja tas-CPU, tal-memorja u tal-GPU. Is-sensuri li mhumiex appoġġjati jintwerew fl-UI.
- **Prestazzjoni tas-sistema:** Ara l-użu riċenti tas-CPU, tal-memorja u tal-GPU. Tella' CSV ta' PresentMon biex tara FPS heatmap, l-FPS medju u l-1% low.
- **Id-dijanjostika:** Agħżel fajl wieħed jew aktar tal-logs tal-logħba biex issegwi l-entrati l-ġodda, tfittex fihom, u tiffiltra skont is-severità. Il-fajls li tagħżel jibqgħu mfakkra fuq il-kompjuter tiegħek.
- **Bug reports:** Oħloq rapporti strutturati, aġġorna l-istatus tagħhom, ara l-Markdown qabel, u esportahom bħala fajls Markdown.
- **Settings:** Issettja l-preferenzi lokali biex tissejvja s-sessjonijiet.
- **Aġġornamenti awtomatiċi:** Il-verżjonijiet ippakkjati għall-Windows jistgħu jiċċekkjaw il-GitHub Releases, iniżżlu u jivverifikaw l-aħħar verżjoni tal-launcher, u mbagħad jerġgħu jibdew bil-verżjoni l-ġdida.

## Rekwiżiti

- Huwa rakkomandat Windows 10 jew aktar ġdid għat-tnedija tal-logħob u għas-sensuri tal-hardware.
- Python 3.13 jew aktar ġdid.
- [uv](https://docs.astral.sh/uv/getting-started/installation/) biex tinstalla u tħaddem il-proġett.
- CSV ta' PresentMon biex timla l-FPS heatmap. BugSquadLauncher jaqra l-fajls tal-capture; ma jibdiex sessjonijiet ta' capture ta' PresentMon.

## Installazzjoni

Ikklonja r-repożitorju u ssinkronizza d-dipendenzi tiegħu:

```powershell
git clone https://github.com/unclemelo/BugSqaudLauncher.git
cd BugSqaudLauncher
uv sync
```

## Kif tħaddmu

Ibda l-applikazzjoni mid-direttorju tal-proġett:

```powershell
uv run python main.py
```

## Ibni eżekutibbli għall-Windows

Oħloq eżekutibbli standalone, b'tieqa, bl-ikona tal-applikazzjoni, il-fajls QML, il-fonts u l-fonts tal-ikoni ta' QtAwesome inklużi:

```powershell
uv sync --locked --group dev
uv run pyinstaller --clean --noconfirm BugSquadLauncher.spec
```

L-eżekutibbli jinkiteb f'`dist/BugSquadLauncher.exe`. L-ewwel tnedija tista' tieħu aktar ħin għax PyInstaller ikollu jiftaħ ir-runtime ta' Qt li jkun ġewwa fih. Aqsam il-`.exe` li nbena għall-Windows; il-build hija speċifika għall-pjattaforma.

Il-builds tar-release għall-Windows jinkludu helper għall-aġġornament u manifest SHA-256 flimkien mal-launcher. Agħfas l-ikona tad-download fit-toolbar ta' fuq biex tiċċekkja għall-aħħar release ta' GitHub u tinstallaha. Installazzjonijiet eżistenti jridu jinstallaw darba release li fiha l-aġġornament qabel ma jkunu jistgħu jaġġornaw lilhom infushom. Il-pakkett attwali għal-Linux ma jappoġġjax aġġornamenti minn ġewwa l-app.

## Kif tibda

1. Iftaħ **Il-librerija tal-logħob** u żid l-eżekutibbli ta' logħba. L-istampi u l-profili tat-tnedija mhumiex obbligatorji.
2. Ibda logħba mill-kard tagħha fil-librerija. Il-launcher jirreġistra s-sessjoni u jaġġorna **Logħob riċenti** fid-dashboard.
3. Iftaħ **Id-dijanjostika** u agħżel il-fajls tal-logs tal-logħba (`.log`, `.txt` jew fajls tat-test oħra) biex issegwihom waqt li jinbidlu.
4. Fid-**dashboard**, agħżel **Load CSV…** fl-FPS heatmap biex teżamina capture CSV ta' PresentMon.
5. Uża **Bug reports** biex tirreġistra problema u tesportaha biex taqsamha mat-tim tiegħek.

## Data lokali

Ir-rekords tal-librerija u s-sessjonijiet tal-logħob jużaw database SQLite lokali. Il-bug reports u l-preferenzi tal-applikazzjoni wkoll jinħażnu fil-postijiet tad-data u tas-settings tal-utent tas-sistema operattiva. Il-fajls tal-logs tal-logħob u l-captures ta' PresentMon jinqraw mill-postijiet li tagħżel int; l-applikazzjoni ma ttellagħhom imkien.

Il-launcher jikteb il-log dijanjostiku tiegħu separatament mill-fajls tal-logs tal-logħob li tagħżel fil-paġna **Id-dijanjostika**.

## Kontrolli għall-iżvilupp

Ħaddem it-testijiet u l-kontrolli statiċi mid-direttorju tal-proġett:

```powershell
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

## Liċenzja

BugSquadLauncher huwa liċenzjat taħt il-[MIT License](LICENSE).
