# Dashboard Empresa X

Dashboard operacional (Streamlit) — Gestão e Visualização de Informação, IACD/UP.

## Executar localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run dashboard_app.py
```

## Deploy

Publicável via [Streamlit Community Cloud](https://share.streamlit.io) (ligar ao GitLab) ou Docker.

- **Entry point:** `dashboard_app.py`
- **Estáticos:** pasta `static/` (modelos GLB, scripts JS)
