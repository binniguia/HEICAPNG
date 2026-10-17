"""Build the Windows x64 portable and its distributable ZIP."""
import ast
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ASSETS = (
    '2609_Icon_512x512.png', 'binniguia.ico', 'folder_icon.png',
    'play_icon.png', 'support_me_on_kofi_dark.png',
    'support_me_on_kofi_badge_dark.png', 'taco.png',
)


def version():
    tree = ast.parse((ROOT / 'ui.py').read_text(encoding='utf-8-sig'))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'APP_VERSION' for t in node.targets):
            return ast.literal_eval(node.value)
    raise RuntimeError('APP_VERSION no encontrada')


def build():
    if sys.platform != 'win32' or platform.architecture()[0] != '64bit':
        raise SystemExit('La compilación requiere Windows y Python de 64 bits.')
    from PyInstaller.utils.hooks.tcl_tk import tcltk_info
    if not tcltk_info.available:
        raise SystemExit('Tkinter no está disponible para empaquetar. Ejecuta la compilación en una sesión de escritorio con Python completo.')
    os.environ['PYINSTALLER_CONFIG_DIR'] = str(ROOT / 'build' / 'pyinstaller-cache')
    output = ROOT / 'dist'
    output.mkdir(exist_ok=True)
    command = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean',
               '--onefile', '--windowed', '--noupx', '--name', 'HEICAPNG',
               '--distpath', str(output), '--workpath', str(ROOT / 'build'),
               '--specpath', str(ROOT / 'build'),
               '--icon', str(ROOT / 'assets' / 'binniguia.ico'),
               '--collect-all', 'ttkbootstrap', '--collect-all', 'pillow_heif']
    for name in ASSETS:
        command += ['--add-data', f'{ROOT / "assets" / name}:Assets']
    command.append(str(ROOT / 'main.py'))
    subprocess.run(command, cwd=ROOT, check=True)
    executable = output / 'HEICAPNG.exe'
    from PyInstaller.archive.readers import CArchiveReader
    entries = CArchiveReader(str(executable)).toc
    if not any('_tkinter' in name for name in entries) or not any('libheif' in name.lower() for name in entries):
        raise RuntimeError('El ejecutable no contiene Tkinter o libheif; no se publicará.')
    normalized = {name.replace(chr(92), '/') for name in entries}
    if not all(f'Assets/{name}' in normalized for name in ASSETS):
        raise RuntimeError('Faltan recursos gráficos en el ejecutable; no se publicará.')
    current_version = version()
    archive = output / f'HEICAPNG-{current_version}-windows-x64.zip'
    instructions = (
        f'HEICAPNG {current_version} — Windows 10/11 de 64 bits\n\n'
        'Extrae el ZIP y abre HEICAPNG.exe. No requiere instalar Python.\n'
        'Selecciona una carpeta e inicia la conversión. Los resultados se guardan\n'
        'en su subcarpeta PNG y los originales permanecen intactos.\n'
        'La aplicación no tiene firma digital; Windows puede mostrar avisos.\n'
        'Consulta readme.md, license y branding.md antes de redistribuir.\n'
    )
    manifest = {
        'version': current_version, 'python': platform.python_version(),
        'platform': platform.platform(),
        'packages': {d.metadata['Name']: d.version for d in metadata.distributions()},
    }
    # Include the license notices supplied by installed runtime dependencies.
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as bundle:
        bundle.write(executable, 'HEICAPNG.exe')
        for filename in ('readme.md', 'license', 'branding.md'):
            bundle.write(ROOT / filename, filename)
        bundle.writestr('LEEME.txt', instructions)
        bundle.writestr('BUILD-INFO.json', json.dumps(manifest, indent=2))
        for package in ('Pillow', 'pillow-heif', 'ttkbootstrap', 'PyInstaller'):
            distribution = metadata.distribution(package)
            for file in distribution.files or []:
                lower = str(file).lower()
                if any(word in lower for word in ('license', 'copying', 'notice')):
                    source = Path(distribution.locate_file(file))
                    if source.is_file():
                        bundle.write(source, f'licenses/{package}/{file}')
        python_license = Path(sys.base_prefix) / 'LICENSE.txt'
        if python_license.is_file():
            bundle.write(python_license, 'licenses/Python-LICENSE.txt')
        for file in (Path(sys.base_prefix) / 'tcl').rglob('license*'):
            if file.is_file():
                bundle.write(file, 'licenses/tcl-tk/' + str(file.relative_to(Path(sys.base_prefix) / 'tcl')))
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    (output / 'SHA256SUMS.txt').write_text(f'{checksum}  {archive.name}\n', encoding='utf-8')
    print(f'Portable: {archive}')


if __name__ == '__main__':
    if '--version' in sys.argv:
        print(version())
    else:
        build()
