from pydantic import BaseModel, Field, ConfigDict


class ProductInput(BaseModel):

    model_config = ConfigDict(
        extra='forbid',
        str_strip_whitespace=True
    )


    sku:str = Field(
        min_length=1,
        max_length=30,
        pattern=r"^[A-Z0-9-]+$"
    )

    name: str = Field(
        min_length=1, 
        max_length=100
    )


    category: str = Field(
        min_length=1,
        max_length=50
    )

    description: str | None = Field(
        default=None,
        max_length=1000
    )

    price_paise: int = Field(
        gt=0, lt=1000000, strict=True
    )

    stock: int = Field(
        default=0,
        ge=0,
        le=10000,
        strict=True
    )

    is_active: bool = True


class StockAdjustment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    delta: int = Field(
        ge=-1000000,
        le=1000000,
        strict=True
    )


