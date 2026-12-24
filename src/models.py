from sqlalchemy import (
    Date,
    Float,
    ForeignKey,
    String,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.connection import Base



class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)

    sku: Mapped[str] = mapped_column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    title: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    sales_records: Mapped[list["WeeklySales"]] = relationship(
        back_populates="product"
    )

    inventory_records: Mapped[list["WeeklyInventory"]] = relationship(
        back_populates="product"
    )



class WeeklySales(Base):
    __tablename__ = "weekly_sales"

    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "week",
            name="uq_weekly_sales_product_week"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False
    )

    week: Mapped[Date] = mapped_column(
        Date,
        nullable=False
    )

    net_items_sold: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    product: Mapped["Product"] = relationship(
        back_populates="sales_records"
    )



class WeeklyInventory(Base):
    __tablename__ = "weekly_inventory"

    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "week",
            name="uq_weekly_inventory_product_week"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False
    )

    week: Mapped[Date] = mapped_column(
        Date,
        nullable=False
    )

    ending_inventory_units: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    inventory_units_sold: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    days_out_of_stock: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    product: Mapped["Product"] = relationship(
        back_populates="inventory_records"
    )
