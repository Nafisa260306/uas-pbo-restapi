import sqlite3
from contextlib import contextmanager
from typing import Iterator

from models import ConflictError, Sparepart


class SparepartRepository:
    def __init__(self, db_path: str = "inventory.db") -> None:
        self.db_path = db_path
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS spareparts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku TEXT NOT NULL UNIQUE,
                    nama TEXT NOT NULL,
                    kategori TEXT NOT NULL,
                    harga INTEGER NOT NULL CHECK (harga >= 0),
                    stok INTEGER NOT NULL CHECK (stok >= 0)
                )
                """
            )

    @staticmethod
    def _row_to_entity(row: sqlite3.Row) -> Sparepart:
        return Sparepart(
            id=row["id"],
            sku=row["sku"],
            nama=row["nama"],
            kategori=row["kategori"],
            harga=row["harga"],
            stok=row["stok"],
        )

    def create(self, item: Sparepart) -> Sparepart:
        try:
            with self._connect() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO spareparts (sku, nama, kategori, harga, stok)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (item.sku, item.nama, item.kategori, item.harga, item.stok),
                )
                item.id = cursor.lastrowid
                return item
        except sqlite3.IntegrityError as exc:
            raise ConflictError(f"SKU '{item.sku}' sudah terdaftar.") from exc

    def list_all(self, kategori: str | None = None) -> list[Sparepart]:
        with self._connect() as conn:
            if kategori:
                rows = conn.execute(
                    "SELECT * FROM spareparts WHERE LOWER(kategori) = LOWER(?) ORDER BY id DESC",
                    (kategori.strip(),),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM spareparts ORDER BY id DESC").fetchall()
        return [self._row_to_entity(r) for r in rows]

    def get_by_id(self, item_id: int) -> Sparepart | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM spareparts WHERE id = ?", (item_id,)).fetchone()
        return self._row_to_entity(row) if row else None

    def update(self, item: Sparepart) -> Sparepart:
        if item.id is None:
            raise ValueError("ID wajib ada untuk proses update.")
        try:
            with self._connect() as conn:
                conn.execute(
                    """
                    UPDATE spareparts
                    SET sku = ?, nama = ?, kategori = ?, harga = ?, stok = ?
                    WHERE id = ?
                    """,
                    (item.sku, item.nama, item.kategori, item.harga, item.stok, item.id),
                )
                return item
        except sqlite3.IntegrityError as exc:
            raise ConflictError(f"SKU '{item.sku}' sudah digunakan data lain.") from exc

    def delete(self, item_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM spareparts WHERE id = ?", (item_id,))
            return cursor.rowcount > 0
