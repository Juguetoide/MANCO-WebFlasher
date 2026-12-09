"""Genera Gen1/catalog.json a partir de los .bin de Gen1/firmware/<dispositivo>/.

Nombres esperados:  <Nombre>-v<version>-update.bin  y  <Nombre>-v<version>-factory.bin
Una version aparece solo si existen los dos archivos. Notas opcionales en Gen1/notas.json.
"""
import json, re
from pathlib import Path

RAIZ = Path('Gen1')
# id de carpeta -> (nombre que se muestra, chip). Una carpeta nueva sin entrada aca se muestra con su nombre y ESP32-S3.
DISPOSITIVOS = {
    'lightgun': ('Pistola (Lightgun)', 'ESP32-S3'),
    'pedal': ('Pedal', 'ESP32'),
}
PATRON = re.compile(r'^.+-v(\d+(?:\.\d+)*)-(update|factory)\.bin$')

notas_ruta = RAIZ / 'notas.json'
notas = json.loads(notas_ruta.read_text(encoding='utf-8')) if notas_ruta.exists() else {}

carpetas = [d.name for d in (RAIZ / 'firmware').iterdir() if d.is_dir()]
ids = [i for i in DISPOSITIVOS if i in carpetas] + sorted(c for c in carpetas if c not in DISPOSITIVOS)

dispositivos = []
for dev in ids:
    nombre, chip = DISPOSITIVOS.get(dev, (dev.capitalize(), 'ESP32-S3'))
    porVersion = {}
    for f in (RAIZ / 'firmware' / dev).iterdir():
        m = PATRON.match(f.name)
        if m:
            porVersion.setdefault(m.group(1), {})[m.group(2)] = f'firmware/{dev}/{f.name}'
    versiones = []
    for v in sorted(porVersion, key=lambda s: tuple(int(x) for x in s.split('.')), reverse=True):
        if len(porVersion[v]) == 2:
            e = {'version': v, 'update': porVersion[v]['update'], 'factory': porVersion[v]['factory']}
            if notas.get(dev, {}).get(v):
                e['note'] = notas[dev][v]
            versiones.append(e)
    dispositivos.append({'id': dev, 'name': nombre, 'chipFamily': chip, 'versions': versiones})

(RAIZ / 'catalog.json').write_text(
    json.dumps({'devices': dispositivos}, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('catalog.json:', {d['id']: [v['version'] for v in d['versions']] for d in dispositivos})
