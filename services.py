from typing import Any

from models import NotFoundError, Sparepart, ValidationError
from repositories import SparepartRepository


class SparepartService:
    def __init__(self, repository: SparepartRepository) -> None:
        self.repo = repository

    @staticmethod
    def _parse_int_field(payload: dict[str, Any], field: str, default: int | None = None) -> int:
        if field not in payload:
            if default is not None:
                return default
            raise ValidationError(f"Field '{field}' wajib diisi.")
        value = payload[field]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValidationError(f"Field '{field}' harus berupa integer.")
        return value

    def create_sparepart(self, payload: dict[str, Any]) -> Sparepart:
        for required in ("sku", "nama", "kategori"):
            if not isinstance(payload.get(required), str):
                raise ValidationError(f"Field '{required}' harus berupa string.")

        entity = Sparepart(
            id=None,
            sku=payload["sku"],
            nama=payload["nama"],
            kategori=payload["kategori"],
            harga=self._parse_int_field(payload, "harga"),
            stok=self._parse_int_field(payload, "stok", default=0),
        )
        return self.repo.create(entity)

    def get_all(self, kategori: str | None = None) -> list[Sparepart]:
        return self.repo.list_all(kategori=kategori)

    def get_by_id(self, item_id: int) -> Sparepart:
        item = self.repo.get_by_id(item_id)
        if not item:
            raise NotFoundError(f"Sparepart dengan id={item_id} tidak ditemukan.")
        return item

    def replace_sparepart(self, item_id: int, payload: dict[str, Any]) -> Sparepart:
        existing = self.get_by_id(item_id)
        for required in ("sku", "nama", "kategori"):
            if not isinstance(payload.get(required), str):
                raise ValidationError(f"Field '{required}' harus berupa string.")

        updated = Sparepart(
            id=existing.id,
            sku=payload["sku"],
            nama=payload["nama"],
            kategori=payload["kategori"],
            harga=self._parse_int_field(payload, "harga"),
            stok=self._parse_int_field(payload, "stok"),
        )
        return self.repo.update(updated)

    def patch_sparepart(self, item_id: int, payload: dict[str, Any]) -> Sparepart:
        existing = self.get_by_id(item_id)
        if not payload:
            raise ValidationError("Payload update tidak boleh kosong.")

        sku = payload["sku"] if "sku" in payload else existing.sku
        nama = payload["nama"] if "nama" in payload else existing.nama
        kategori = payload["kategori"] if "kategori" in payload else existing.kategori
        harga = self._parse_int_field(payload, "harga") if "harga" in payload else existing.harga
        stok = self._parse_int_field(payload, "stok") if "stok" in payload else existing.stok

        for field_name, val in (("sku", sku), ("nama", nama), ("kategori", kategori)):
            if not isinstance(val, str):
                raise ValidationError(f"Field '{field_name}' harus berupa string.")

        updated = Sparepart(
            id=existing.id,
            sku=sku,
            nama=nama,
            kategori=kategori,
            harga=harga,
            stok=stok,
        )
        return self.repo.update(updated)

    def delete_sparepart(self, item_id: int) -> None:
        deleted = self.repo.delete(item_id)
        if not deleted:
            raise NotFoundError(f"Sparepart dengan id={item_id} tidak ditemukan.")
