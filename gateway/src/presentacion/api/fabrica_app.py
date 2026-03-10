from flask import Flask, jsonify, request
from flask_cors import CORS

from aplicacion.casos_uso.enviar_comando_relevador import EnviarComandoRelevador
from aplicacion.casos_uso.obtener_estadisticas import ObtenerEstadisticas
from aplicacion.casos_uso.obtener_historial import ObtenerHistorial
from aplicacion.casos_uso.obtener_ultimas_lecturas import ObtenerUltimasLecturas


def crear_app(
    caso_uso_ultimas: ObtenerUltimasLecturas,
    caso_uso_historial: ObtenerHistorial,
    caso_uso_estadisticas: ObtenerEstadisticas,
    caso_uso_control: EnviarComandoRelevador,
) -> Flask:
    app = Flask(__name__)
    CORS(app)

    @app.get("/api/latest")
    def latest():
        return jsonify(caso_uso_ultimas.ejecutar())

    @app.get("/api/history")
    def history():
        limite = int(request.args.get("limit", "50"))
        return jsonify(caso_uso_historial.ejecutar(limite))

    @app.get("/api/stats")
    def stats():
        return jsonify(caso_uso_estadisticas.ejecutar())

    @app.post("/api/control")
    def control():
        data = request.get_json(silent=True) or {}
        nodo = data.get("nodo")
        estado = data.get("estado")

        if not nodo or estado is None:
            return jsonify({"error": "Campos requeridos: nodo, estado"}), 400

        try:
            caso_uso_control.ejecutar(nodo=nodo, estado=str(estado))
            return jsonify({"ok": True, "mensaje": f"Comando enviado a {nodo}"}), 200
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        except Exception:
            return jsonify({"error": "No fue posible enviar el comando."}), 500

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Recurso no encontrado"}), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return jsonify({"error": "Error interno del servidor"}), 500

    return app
