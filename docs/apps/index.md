# Apps

FEED ships three prototype front doors onto the same Python package, so the logic lives in one place.

```mermaid
flowchart LR
    subgraph Phone
        EXPO["Expo app<br/>React Native · TypeScript"]
    end
    subgraph Laptop / server
        API["FastAPI<br/>apps/api"]
        ST["Streamlit demo<br/>apps/streamlit"]
        PKG["feed package<br/>gate · solvers · pipeline"]
    end
    EXPO -- "POST /v1/route<br/>metadata + concepts only" --> API
    API --> PKG
    ST --> PKG
```

| App | Best for | Run |
|---|---|---|
| [Streamlit demo](streamlit.md) | Poster session on a laptop; explaining the ML | `streamlit run apps/streamlit/app.py` |
| [API](api.md) | Backend for the phone app; integrations | `uvicorn apps.api.main:app --reload --host 0.0.0.0` |
| [Phone app](mobile.md) | Showing the donor experience | `cd apps/mobile && npx expo start` |

!!! info "What is real and what is a placeholder"
    The safety gate, multi-label destination set and facility choice are real code. The **concepts** (mould, spoilage) are answered by the person, because the image model is not trained yet. This is also the concept-bottleneck design: a person can always override a concept.
