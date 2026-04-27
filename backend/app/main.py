import os

from dotenv import load_dotenv
from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import EarningsSummaryPdfRequest, EarningsSummaryResponse
from app.services.earnings_provider import fetch_earnings_data
from app.services.pdf_service import build_pdf
from app.services.summary_service import generate_summary

load_dotenv()

app = FastAPI(title="Internal Earnings Tool API", version="0.1.0")

frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/earnings-summary", response_model=EarningsSummaryResponse)
async def get_earnings_summary(
    query: str = Query(..., description="Company name or ticker symbol"),
) -> EarningsSummaryResponse:
    payload = await fetch_earnings_data(query=query)
    summary = await generate_summary(payload)
    return EarningsSummaryResponse(
        company_name=payload["company_name"],
        ticker=payload["ticker"],
        as_of_date=payload["as_of_date"],
        summary=summary,
        metrics=payload["metrics"],
        highlights=payload["highlights"],
        watchpoints=payload["watchpoints"],
        sources=payload["sources"],
    )


@app.post("/api/earnings-summary/pdf")
async def create_summary_pdf(req: EarningsSummaryPdfRequest) -> Response:
    content = build_pdf(req.summary)
    filename = f"{req.summary.ticker}_earnings_summary.pdf"
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return Response(content=content, media_type="application/pdf", headers=headers)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
