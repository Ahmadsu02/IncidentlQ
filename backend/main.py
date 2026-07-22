from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import summary, timeline, hypotheses, biases, actions, report

app = FastAPI(title="IncidentIQ API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(summary.router, prefix="/api", tags=["summary"])
app.include_router(timeline.router, prefix="/api", tags=["timeline"])
app.include_router(hypotheses.router, prefix="/api", tags=["hypotheses"])
app.include_router(biases.router, prefix="/api", tags=["biases"])
app.include_router(actions.router, prefix="/api", tags=["actions"])
app.include_router(report.router, prefix="/api", tags=["report"])


@app.get("/")
def root():
    return {"status": "IncidentIQ API is running", "docs": "/docs"}