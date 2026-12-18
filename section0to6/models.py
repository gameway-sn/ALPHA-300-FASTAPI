from database import Base

from sqlalchemy import String, INTEGER, DateTime, TEXT, BOOLEAN, CheckConstraint, func, true, text

from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime




class Product(Base):

    __tablename__ = "products"

    __table_args__ = ( 
        CheckConstraint(
                        "price_paise BETWEEN 1 AND 100000000",
                        name = "valid_price"
                
                        ) ,

        CheckConstraint(
            "stock BETWEEN 0 AND 10000",
            name="valid_stock"
        )
                    )



    id:Mapped[int] = mapped_column(primary_key=True)

    sku: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False
    )

    name: Mapped[str] = mapped_column(
        TEXT, nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        TEXT
    )

    category: Mapped[str] = mapped_column(
        String(50), nullable=False
    )


    price_paise: Mapped[int] = mapped_column(
        nullable= False
    )

    stock: Mapped[int] = mapped_column(
        server_default=text('0'), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        BOOLEAN, server_default=true()
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    
    

