from flask import Flask, jsonify, request

from models import ConflictError, NotFoundError, ValidationError
from repositories import SparepartRepository
from services import SparepartService


def create_app(db_path: str = "inventory.db") -> Flask:
    app = Flask(__name__)
    repo = SparepartRepository(db_path=db_path)
    service = SparepartService(repository=repo)

    @app.errorhandler(ValidationError)
    def handle_validation(err: ValidationError):
        return jsonify({"error": str(err)}), 400

    @app.errorhandler(NotFoundError)
    def handle_not_found(err: NotFoundError):
        return jsonify({"error": str(err)}), 404

    @app.errorhandler(ConflictError)
    def handle_conflict(err: ConflictError):
        return jsonify({"error": str(err)}), 409

    @app.get("/api/spareparts")
    def list_spareparts():
        kategori = request.args.get("kategori")
        items = service.get_all(kategori=kategori)
        return jsonify({"data": [i.to_dict() for i in items], "total": len(items)}), 200

    @app.get("/api/spareparts/<int:item_id>")
    def detail_sparepart(item_id: int):
        item = service.get_by_id(item_id)
        return jsonify({"data": item.to_dict()}), 200

    @app.post("/api/spareparts")
    def create_sparepart():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Body harus berupa JSON object."}), 400
        item = service.create_sparepart(payload)
        return jsonify({"message": "Data berhasil dibuat.", "data": item.to_dict()}), 201

    @app.put("/api/spareparts/<int:item_id>")
    def replace_sparepart(item_id: int):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Body harus berupa JSON object."}), 400
        item = service.replace_sparepart(item_id, payload)
        return jsonify({"message": "Data berhasil diperbarui.", "data": item.to_dict()}), 200

    @app.patch("/api/spareparts/<int:item_id>")
    def patch_sparepart(item_id: int):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Body harus berupa JSON object."}), 400
        item = service.patch_sparepart(item_id, payload)
        return jsonify({"message": "Data berhasil diubah sebagian.", "data": item.to_dict()}), 200

    @app.delete("/api/spareparts/<int:item_id>")
    def delete_sparepart(item_id: int):
        service.delete_sparepart(item_id)
        return jsonify({"message": "Data berhasil dihapus."}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
