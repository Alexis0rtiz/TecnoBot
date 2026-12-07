"""Arranque de la edición íntegra de TecnoBot conservada en TecnoBot.zip."""
from pathlib import Path
import hashlib,runpy,tempfile,zipfile
import streamlit as st

@st.cache_resource
def codigo():
    p=Path(__file__).resolve().with_name('TecnoBot.zip')
    if hashlib.sha256(p.read_bytes()).hexdigest()!='acfaa50936abae374f9033ab1ecbfc9ca9421cf941ad21ce4591c679f5401d42':raise ValueError('El proyecto no coincide con la edición publicada.')
    d=Path(tempfile.mkdtemp(prefix='tecnobot-fuentes-'))
    with zipfile.ZipFile(p) as z:z.extractall(d)
    return d
runpy.run_path(str(codigo()/'streamlit_app.py'),run_name='__main__')
