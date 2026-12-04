"""Prepara el proyecto Android generado por Capacitor:
iconos, pantalla de inicio, icono de notificación, permisos y versión."""
import os, re, glob, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res')
ICON = Image.open(os.path.join(ROOT, 'www', 'icon-512.png')).convert('RGBA')
BG_DARK = '#E9BAB2'
BG_LIGHT = (251, 246, 241, 255)

# 1) Iconos del lanzador (todas las densidades, conservando el tamaño de la plantilla)
for path in glob.glob(os.path.join(RES, 'mipmap-*', 'ic_launcher*.png')):
    size = Image.open(path).size
    img = ICON.resize(size, Image.LANCZOS)
    if path.endswith('ic_launcher_round.png'):
        mask = Image.new('L', size, 0)
        ImageDraw.Draw(mask).ellipse((0, 0, size[0] - 1, size[1] - 1), fill=255)
        img.putalpha(mask)
    img.save(path)

bg_xml = os.path.join(RES, 'values', 'ic_launcher_background.xml')
if os.path.exists(bg_xml):
    with open(bg_xml, encoding='utf-8') as f:
        xml = f.read()
    xml = re.sub(r'#[0-9A-Fa-f]{6,8}', BG_DARK, xml)
    with open(bg_xml, 'w', encoding='utf-8') as f:
        f.write(xml)

# 2) Pantalla de inicio: fondo claro con el icono al centro
for path in glob.glob(os.path.join(RES, 'drawable*', 'splash.png')):
    w, h = Image.open(path).size
    canvas = Image.new('RGBA', (w, h), BG_LIGHT)
    s = int(min(w, h) * 0.28)
    icon = ICON.resize((s, s), Image.LANCZOS)
    mask = Image.new('L', (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.22), fill=255)
    canvas.paste(icon, ((w - s) // 2, (h - s) // 2), mask)
    canvas.convert('RGB').save(path)

# 3) Icono pequeño para la barra de notificaciones (blanco sobre transparente)
for folder, size in [('drawable', 48), ('drawable-mdpi', 24), ('drawable-hdpi', 36), ('drawable-xhdpi', 48), ('drawable-xxhdpi', 72), ('drawable-xxxhdpi', 96)]:
    os.makedirs(os.path.join(RES, folder), exist_ok=True)
    k = 8
    big = Image.new('RGBA', (size * k, size * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    S = size * k
    d.rounded_rectangle((S * .12, S * .12, S * .88, S * .88), radius=S * .16, outline=(255, 255, 255, 255), width=int(S * .09))
    d.line([(S * .30, S * .52), (S * .45, S * .66), (S * .71, S * .36)], fill=(255, 255, 255, 255), width=int(S * .11), joint='curve')
    big.resize((size, size), Image.LANCZOS).save(os.path.join(RES, folder, 'ic_stat_notify.png'))

# 4) Permisos de notificaciones y alarmas exactas
manifest = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
with open(manifest, encoding='utf-8') as f:
    m = f.read()
for perm in ['android.permission.POST_NOTIFICATIONS', 'android.permission.SCHEDULE_EXACT_ALARM', 'android.permission.RECEIVE_BOOT_COMPLETED', 'android.permission.WAKE_LOCK']:
    if perm not in m:
        m = m.replace('</manifest>', f'    <uses-permission android:name="{perm}" />\n</manifest>')
with open(manifest, 'w', encoding='utf-8') as f:
    f.write(m)

# 5) Versión: cada compilación aumenta el número para poder actualizar sin desinstalar
run = int(os.environ.get('GITHUB_RUN_NUMBER', '1'))
gradle = os.path.join(ROOT, 'android', 'app', 'build.gradle')
with open(gradle, encoding='utf-8') as f:
    g = f.read()
g = re.sub(r'versionCode \d+', f'versionCode {run}', g)
g = re.sub(r'versionName "[^"]*"', f'versionName "1.0.{run}"', g)
with open(gradle, 'w', encoding='utf-8') as f:
    f.write(g)
print('Recursos de Android listos, versión 1.0.%d' % run)
