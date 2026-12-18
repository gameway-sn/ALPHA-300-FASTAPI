from fastapi import (
    FastAPI, HTTPException, Depends, Response, Query,
    status, Response
)


from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import Base,engine, get_db
from models import Product
from schemas import ProductInput, StockAdjustment


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Ware house management api",
    description="software",
    version="1.0.0"
)

#Helper fuctions

def fetch_product(db: Session, id:int, lock: bool = False):

    product = db.get(Product, id, with_for_update=lock)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail= "product not found"
        )

    return product


def commit_changes(db: Session):

    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Not Processsed"
        )


@app.get("/")
def root():
    return {"message": "welcome to the app"}

@app.post("/products")
def create_product(product: ProductInput ,db: Session = Depends(get_db)):

    new_product = Product(**product.model_dump())

    db.add(new_product)

    commit_changes(db)

    db.refresh(new_product)

    return new_product

@app.get("/products")
def get_products(
    db:Session = Depends(get_db),
    category: str|None = None,
    search: str|None = None,
    active: bool | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    skip: int = Query(default=0, ge=0)
):

    stmt = select(Product)

    if category is not None:
        stmt = stmt.where(Product.category == category)

    if search is not None:
        stmt = stmt.where(Product.name.ilike(f"{search}%"))

    if active is not None:
        stmt = stmt.where(Product.is_active == active)

    stmt = (stmt.order_by(Product.id.desc())
        .limit(limit)
        .offset(skip)    
    )

    products = db.scalars(stmt).fetchall()

    return products



@app.get("/products/low-stock")
def low_stock(
    threshold: int = Query(default=5, ge=0, le=100000),
    db: Session = Depends(get_db)
):

    stmt = (select(Product)
            .where((Product.stock <= threshold),
            Product.is_active.is_(True))
            .order_by(Product.stock.asc(), Product.id.asc())
            )

    products = db.scalars(stmt).fetchall()

    return products


@app.get("/products/{id}")
def get_product(
    id: int,
    db: Session = Depends(get_db)
):
    product = fetch_product(db, id)

    return product


@app.put("/products/{id}")
def update_product(
    id: int,
    updated_product: ProductInput,
    db: Session = Depends(get_db)
):

    product = fetch_product(db, id, lock=True)

    updates = updated_product.model_dump()

    for key, val in updates.items():
        setattr(product, key, val)

    commit_changes(db)

    db.refresh(product)

    return product


@app.patch("/products/{id}")
def adjust_stock(
    adjustment: StockAdjustment,
    id: int,
    db: Session = Depends(get_db)
):

    if adjustment.delta == 0:
        raise HTTPException(
            status_code=422,
            detail="Stock adjustment cannot be zero"
        )

    

    product = fetch_product(db, id, lock=True)

    new_stock = product.stock + adjustment.delta

    if new_stock < 0:
        raise HTTPException(
            status_code=409,
            detail="Insufficient stock"
        )
    if new_stock > 10_000:
        raise HTTPException(
            status_code=409,
            detail="Max capacity"
        )

    product.stock = new_stock

    commit_changes(db)

    db.refresh(product)

    return product


@app.delete(
    "/products/{id}", status_code= status.HTTP_204_NO_CONTENT
)

def delete_product(
    id: int,
    db: Session = Depends(get_db)
):

    product = fetch_product(db, id, lock=True)

    if product.stock > 0:
        raise HTTPException(
            status_code=409,
            detail ="cannot delete stock available"
        )

    db.delete(product)

    commit_changes(db)

    return Response(status_code=204)


