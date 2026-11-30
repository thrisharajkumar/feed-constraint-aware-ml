# Streamlit demo

A browser demo for explaining FEED at a poster or in a meeting. It imports the `feed` package directly.

```bash
pip install -e ".[app]"
streamlit run apps/streamlit/app.py
```

![Streamlit demo](../assets/streamlit_route.png)

## Tabs

| Tab | Shows |
|---|---|
| **Route an item** | Photo upload (kept in memory only), metadata, volunteer concept check → valid destination chips with reasons → assigned facility on a district map → time budget for every shelter against the 4 h limit |
| **Simulate a district** | 10–200 synthetic items; exact SCIP solution vs. the capacity-and-distance rule; kg by destination; landfill share; unsafe donated kg |
| **Safety trade-off** | The paper's detector-sensitivity results and what they mean |

## Free hosting

1. Push the repo to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), choose the repo and set the main file to `apps/streamlit/app.py`.
3. Streamlit Community Cloud installs `apps/streamlit/requirements.txt`.

You get a public URL to put on your poster as a QR code.
