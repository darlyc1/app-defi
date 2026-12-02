"""Descarga el CSV original usando la copia pública y valida que pueda leerse."""
from pathlib import Path
from urllib.request import urlopen, Request
from core import SOURCE_MIRROR, load_csv

out=Path(__file__).with_name('marketing_campaign.csv')
if out.exists():
    print(f'Ya existe: {out}')
else:
    print('Descargando respaldo CSV…')
    req=Request(SOURCE_MIRROR,headers={'User-Agent':'CustomerInsightsSchoolProject/1.0'})
    with urlopen(req,timeout=30) as response:
        data=response.read()
    if not data.startswith(b'ID\tYear_Birth\t'):
        raise ValueError('La respuesta no corresponde al CSV esperado.')
    out.write_bytes(data)
frame=load_csv(out)
print(f'Listo: {len(frame)} clientes, {len(frame.columns)} columnas en {out}')
