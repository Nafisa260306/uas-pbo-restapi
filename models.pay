from dataclasses import dataclass
from typing import Any


class ValidationError(Exception):
    """Raised when input data violates domain constraints."""


class NotFoundError(Exception):
    """Raised when a requested resource does not exist."""


class ConflictError(Exception):
    """Raised when a unique constraint is violated."""


@dataclass
class Sparepart:
    id: int | None
    sku: str
    nama: str
    kategori: str
    harga: int
    stok: int

    def __post_init__(self) -> None:
        self.sku = self.sku.strip().upper()
        self.nama = self.nama.strip()
        self.kategori = self.kategori.strip()

        if not self.sku or len(self.sku) < 3:
            raise ValidationError("SKU minimal 3 karakter.")
        if not self.nama:
            raise ValidationError("Nama sparepart wajib diisi.")
        if not self.kategori:
            raise ValidationError("Kategori wajib diisi.")
        if not isinstance(self.harga, int) or isinstance(self.harga, bool) or self.harga < 0:
            raise ValidationError("Harga harus berupa bilangan bulat >= 0.")
        if not isinstance(self.stok, int) or isinstance(self.stok, bool) or self.stok < 0:
            raise ValidationError("Stok harus berupa bilangan bulat >= 0.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "sku": self.sku,
            "nama": self.nama,
            "kategori": self.kategori,
            "harga": self.harga,
            "stok": self.stok,
        }
