# Security

SlideReel runs locally and only writes inside its working folder and its caches:
- `~/.cache/slidereel/`
- the user font folder, for previews

Network access is limited to:
- `raw.githubusercontent.com/google/fonts` and `registry.npmjs.org/@fontsource/*` (font files)
- `raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets` (3D sample models, only when asked)
- image sources the agent finds or the user chooses

The skill never runs downloaded code. Fonts and models are parsed as data.

The one-line installers in the repository root (`install.sh`, `install.ps1`) download this repository's
own source archive from GitHub, copy one folder and run `pip install`. Read them before piping them into
a shell, or use `npx skills add` or a manual copy instead.

Report a vulnerability privately through GitHub's **Security → Report a vulnerability** on this repository.
