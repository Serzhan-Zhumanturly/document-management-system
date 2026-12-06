from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Document Management System",
    version="1.0.0",
    description="Электрондық құжат айналымының ақпараттық жүйесі",
)


@app.get("/health")
def health(db: Session = Depends(get_db)):
    from sqlalchemy import text

    try:
        db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )

    return {"status": "healthy"}


@app.post(
    "/documents",
    response_model=schemas.DocumentResponse,
    status_code=201,
)
def create_document(
    document: schemas.DocumentCreate,
    db: Session = Depends(get_db),
):
    new_document = models.Document(**document.model_dump())

    db.add(new_document)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Document number already exists",
        )

    db.refresh(new_document)
    return new_document


@app.get(
    "/documents",
    response_model=list[schemas.DocumentResponse],
)
def list_documents(db: Session = Depends(get_db)):
    return db.query(models.Document).all()


@app.get(
    "/documents/{document_id}",
    response_model=schemas.DocumentResponse,
)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = db.get(models.Document, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return document


@app.patch(
    "/documents/{document_id}/status",
    response_model=schemas.DocumentResponse,
)
def update_status(
    document_id: int,
    data: schemas.StatusUpdate,
    db: Session = Depends(get_db),
):
    allowed = {"registered", "review", "approved", "rejected"}

    if data.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail="Invalid status",
        )

    document = db.get(models.Document, document_id)

    if not document:
        raise HTTPException(status_code=404)

    document.status = data.status
    db.commit()
    db.refresh(document)

    return document


@app.post(
    "/documents/{document_id}/resolutions",
    response_model=schemas.ResolutionResponse,
    status_code=201,
)
def add_resolution(
    document_id: int,
    data: schemas.ResolutionCreate,
    db: Session = Depends(get_db),
):
    document = db.get(models.Document, document_id)

    if not document:
        raise HTTPException(status_code=404)

    resolution = models.Resolution(
        document_id=document_id,
        **data.model_dump(),
    )

    db.add(resolution)
    db.commit()
    db.refresh(resolution)

    return resolution


@app.get(
    "/documents/{document_id}/resolutions",
    response_model=list[schemas.ResolutionResponse],
)
def list_resolutions(
    document_id: int,
    db: Session = Depends(get_db),
):
    if not db.get(models.Document, document_id):
        raise HTTPException(status_code=404)

    return (
        db.query(models.Resolution)
        .filter(models.Resolution.document_id == document_id)
        .all()
    )
