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

# 5) Widget de post-its para la pantalla de inicio
import shutil
JAVA_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'app', 'mispendientes', 'tareas')
os.makedirs(JAVA_DIR, exist_ok=True)
for f in ('PendientesWidget.java', 'MainActivity.java'):
    shutil.copy(os.path.join(ROOT, 'android-extra', 'java', f), os.path.join(JAVA_DIR, f))

def write(rel, text):
    path = os.path.join(RES, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)

ANDROID = 'xmlns:android="http://schemas.android.com/apk/res/android"'
write('drawable/widget_bg.xml', f'''<?xml version="1.0" encoding="utf-8"?>
<shape {ANDROID} android:shape="rectangle">
    <gradient android:angle="315" android:startColor="#FFFBF6F1" android:endColor="#FFF9E6E2"/>
    <corners android:radius="26dp"/>
</shape>''')
write('drawable/widget_add.xml', f'''<?xml version="1.0" encoding="utf-8"?>
<shape {ANDROID} android:shape="oval">
    <gradient android:angle="315" android:startColor="#FFEDB9B1" android:endColor="#FFC67F8A"/>
</shape>''')
POSTITS = {'sg': ('#FFDCE9F8', '#FF93B5DE'), 'mugsa': ('#FFF7E4CD', '#FFD58C67'), 'esp': ('#FFEAE2F9', '#FFB6A4E2'), 'per': ('#FFE2EEDB', '#FFA2C29A')}
for key, (fill, edge) in POSTITS.items():
    # Papel pastel con una franja superior más intensa, como cinta adhesiva
    write(f'drawable/postit_{key}.xml', f'''<?xml version="1.0" encoding="utf-8"?>
<layer-list {ANDROID}>
    <item><shape android:shape="rectangle"><solid android:color="{fill}"/><corners android:radius="6dp"/></shape></item>
    <item android:height="5dp" android:gravity="top"><shape android:shape="rectangle"><solid android:color="{edge}"/><corners android:topLeftRadius="6dp" android:topRightRadius="6dp"/></shape></item>
</layer-list>''')

cells = ''
for r in range(3):
    cells += '\n    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal">'
    for c2 in range(2):
        i = r * 2 + c2
        rot = ['-1.6', '1.4', '1.2', '-1.3', '-1.1', '1.5'][i]
        cells += f'''
        <LinearLayout android:id="@+id/w_row{i}" android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1"
            android:layout_margin="5dp" android:orientation="vertical" android:padding="10dp" android:paddingTop="12dp"
            android:rotation="{rot}" android:minHeight="66dp" android:background="@drawable/postit_per" android:visibility="gone">
            <TextView android:id="@+id/w_badge{i}" android:layout_width="wrap_content" android:layout_height="wrap_content"
                android:textSize="10sp" android:textStyle="bold" android:textColor="#A4636F"/>
            <TextView android:id="@+id/w_title{i}" android:layout_width="match_parent" android:layout_height="wrap_content"
                android:layout_marginTop="3dp" android:textSize="13sp" android:textColor="#3B3236" android:maxLines="3" android:ellipsize="end"/>
            <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="end"
                android:text="{'✿' if i % 2 == 0 else '✦'}" android:textSize="11sp" android:textColor="#B3A08C" android:alpha="0.7"/>
        </LinearLayout>'''
    cells += '\n    </LinearLayout>'

write('layout/widget_hoy.xml', f'''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout {ANDROID} android:id="@+id/w_root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:padding="12dp" android:background="@drawable/widget_bg">
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical"
        android:paddingStart="4dp" android:paddingEnd="2dp" android:layout_marginBottom="4dp">
        <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical">
            <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="✿ Lo importante ✦"
                android:textSize="19sp" android:textStyle="bold|italic" android:fontFamily="serif" android:textColor="#4A3A40"/>
            <TextView android:id="@+id/w_sub" android:layout_width="wrap_content" android:layout_height="wrap_content"
                android:textSize="11sp" android:textColor="#8C7F84" android:maxLines="1" android:ellipsize="end"/>
        </LinearLayout>
        <TextView android:id="@+id/w_add" android:layout_width="40dp" android:layout_height="40dp" android:gravity="center"
            android:text="+" android:textSize="24sp" android:textColor="#FFFFFF" android:background="@drawable/widget_add"
            android:contentDescription="Agregar pendiente"/>
    </LinearLayout>
    <TextView android:id="@+id/w_empty" android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="center"
        android:padding="14dp" android:text="Nada urgente por hoy ✿" android:textSize="14sp" android:textStyle="italic"
        android:fontFamily="serif" android:textColor="#8C7F84" android:visibility="gone"/>{cells}
    <TextView android:id="@+id/w_more" android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="end"
        android:paddingEnd="8dp" android:textSize="11sp" android:textStyle="bold" android:textColor="#A4636F" android:visibility="gone"/>
</LinearLayout>''')

write('xml/widget_hoy_info.xml', f'''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider {ANDROID}
    android:minWidth="250dp" android:minHeight="180dp"
    android:minResizeWidth="180dp" android:minResizeHeight="110dp"
    android:targetCellWidth="4" android:targetCellHeight="3"
    android:updatePeriodMillis="1800000"
    android:initialLayout="@layout/widget_hoy" android:previewLayout="@layout/widget_hoy"
    android:resizeMode="horizontal|vertical" android:widgetCategory="home_screen"
    android:description="@string/widget_desc"/>''')
write('values/widget_strings.xml', '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="widget_desc">Post-its con lo vencido, lo de hoy y tus tareas fijadas</string>
    <string name="widget_label">Mis pendientes · Post-its</string>
</resources>''')

with open(manifest, encoding='utf-8') as f:
    m = f.read()
if 'PendientesWidget' not in m:
    receiver = '''
        <receiver android:name=".PendientesWidget" android:exported="false" android:label="@string/widget_label">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data android:name="android.appwidget.provider" android:resource="@xml/widget_hoy_info" />
        </receiver>
    </application>'''
    m = m.replace('</application>', receiver, 1)
if 'android:scheme="mispendientes"' not in m:
    deeplink = '''
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="mispendientes" />
            </intent-filter>
        </activity>'''
    m = m.replace('</activity>', deeplink, 1)
with open(manifest, 'w', encoding='utf-8') as f:
    f.write(m)

# 6) Versión: cada compilación aumenta el número para poder actualizar sin desinstalar
run = int(os.environ.get('GITHUB_RUN_NUMBER', '1'))
gradle = os.path.join(ROOT, 'android', 'app', 'build.gradle')
with open(gradle, encoding='utf-8') as f:
    g = f.read()
g = re.sub(r'versionCode \d+', f'versionCode {run}', g)
g = re.sub(r'versionName "[^"]*"', f'versionName "1.0.{run}"', g)
with open(gradle, 'w', encoding='utf-8') as f:
    f.write(g)
print('Recursos de Android listos, versión 1.0.%d' % run)
