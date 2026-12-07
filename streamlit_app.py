"""Arranque de la edición íntegra de TecnoBot conservada en TecnoBot.zip."""
from pathlib import Path
import hashlib,runpy,tempfile,zipfile
import streamlit as st

@st.cache_resource
def codigo():
    p=Path(__file__).resolve().with_name('TecnoBot.zip')
    if hashlib.sha256(p.read_bytes()).hexdigest()!='688ef3bbb52220851b572821b1af394790ac04e263bccbabd637e14e487f5d09':raise ValueError('El proyecto no coincide con la edición publicada.')
    d=Path(tempfile.mkdtemp(prefix='tecnobot-fuentes-'))
    with zipfile.ZipFile(p) as z:z.extractall(d)
    return d
runpy.run_path(str(codigo()/'streamlit_app.py'),run_name='__main__')
