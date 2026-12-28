from datetime import datetime
import json
import math
import os

ARCHIVO_DATOS = "control_vehiculo.json"


class ControlVehiculo:

    def __init__(self):
        self.datos = self.cargar_datos()
        self.velocidad = 0
        self.gps_conectado = False
        self.lat_anterior = None
        self.lon_anterior = None
        self.distancia_viaje_actual = 0.0
        self.viaje_activo = False
        self._km_sin_guardar = 0.0

    def cargar_datos(self):
        if os.path.exists(ARCHIVO_DATOS):
            try:
                with open(ARCHIVO_DATOS, "r", encoding="utf-8") as f:
                    datos = json.load(f)
                    if "km_mensual" not in datos:
                        datos["km_mensual"] = {}
                    return datos
            except:
                pass
        return {
            "combustible": [],
            "notas": [],
            "km_mensual": {},
            "billetes": {
                "200": 0,
                "100": 0,
                "50": 0,
                "20": 0,
                "10": 0,
                "5": 0,
                "1": 0,
            },
            "config": {"precio_litro": 6.50, "km_total": 0.0},
        }

    def guardar(self):
        with open(ARCHIVO_DATOS, "w", encoding="utf-8") as f:
            json.dump(self.datos, f, indent=2, ensure_ascii=False)

    def _clave_mes_actual(self):
        return datetime.now().strftime("%Y-%m")

    def _haversine_km(self, lat1, lon1, lat2, lon2):
        r = 6371.0
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)
        a = (
            math.sin(dphi / 2) ** 2
            + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
        )
        return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    def actualizar_posicion_gps(self, lat, lon, velocidad_ms=None):
        self.gps_conectado = True

        if velocidad_ms is not None and velocidad_ms >= 0:
            self.velocidad = int(round(velocidad_ms * 3.6))

        if self.lat_anterior is not None and self.lon_anterior is not None:
            delta_km = self._haversine_km(
                self.lat_anterior, self.lon_anterior, lat, lon
            )
            if 0.003 <= delta_km <= 5.0:
                self.datos["config"]["km_total"] = round(
                    self.datos["config"]["km_total"] + delta_km, 3
                )
                clave_mes = self._clave_mes_actual()
                km_mes_act = self.datos.setdefault("km_mensual", {}).get(
                    clave_mes, 0.0
                )
                self.datos["km_mensual"][clave_mes] = round(
                    km_mes_act + delta_km, 3
                )

                if self.viaje_activo:
                    self.distancia_viaje_actual += delta_km

                self._km_sin_guardar += delta_km
                if self._km_sin_guardar >= 0.2:
                    self.guardar()
                    self._km_sin_guardar = 0.0

        self.lat_anterior = lat
        self.lon_anterior = lon

    def registrar_carga(self, monto_pagado, fecha=None):
        fecha = fecha or datetime.now()
        precio = self.datos["config"]["precio_litro"]
        litros = monto_pagado / precio if precio > 0 else 0

        entrada = {
            "id": len(self.datos["combustible"]) + 1,
            "fecha": fecha.strftime("%Y-%m-%d %H:%M"),
            "anio": fecha.year,
            "mes": fecha.month,
            "precio_litro": precio,
            "monto": round(monto_pagado, 2),
            "litros": round(litros, 4),
        }
        self.datos["combustible"].append(entrada)
        self.guardar()
        return entrada

    def eliminar_ultima_carga(self):
        if self.datos.get("combustible"):
            self.datos["combustible"].pop()
            self.guardar()
            return True
        return False

    def agregar_nota(self, titulo, contenido, tipo="general"):
        nota = {
            "id": len(self.datos["notas"]) + 1,
            "fecha": datetime.now().strftime("%Y-%m-%d"),
            "titulo": titulo,
            "contenido": contenido,
            "tipo": tipo,
        }
        self.datos["notas"].append(nota)
        self.guardar()
        return nota

    def eliminar_nota(self, nota_id):
        self.datos["notas"] = [
            n for n in self.datos["notas"] if n["id"] != nota_id
        ]
        self.guardar()

    def obtener_totales(self):
        ahora = datetime.now()
        mes_actual = ahora.month
        anio_actual = ahora.year
        compras = self.datos["combustible"]

        gasto_mes = sum(
            c["monto"]
            for c in compras
            if c["mes"] == mes_actual and c["anio"] == anio_actual
        )
        gasto_anio = sum(c["monto"] for c in compras if c["anio"] == anio_actual)
        gasto_total = sum(c["monto"] for c in compras)
        litros_mes = sum(
            c["litros"]
            for c in compras
            if c["mes"] == mes_actual and c["anio"] == anio_actual
        )
        litros_anio = sum(
            c["litros"] for c in compras if c["anio"] == anio_actual
        )
        litros_total = sum(c["litros"] for c in compras)

        return {
            "gasto_mes": round(gasto_mes, 2),
            "gasto_anio": round(gasto_anio, 2),
            "gasto_total": round(gasto_total, 2),
            "litros_mes": round(litros_mes, 2),
            "litros_anio": round(litros_anio, 2),
            "litros_total": round(litros_total, 2),
        }

    def obtener_reporte(self):
        totales = self.obtener_totales()
        clave_mes = self._clave_mes_actual()
        km_mes = self.datos.get("km_mensual", {}).get(clave_mes, 0.0)
        litros_mes = totales["litros_mes"]
        gasto_mes = totales["gasto_mes"]

        # Si hay datos del mes, usa el mes; si no, usa el histórico
        if litros_mes > 0 and km_mes > 0:
            km_por_litro = km_mes / litros_mes
        elif totales["litros_total"] > 0:
            km_por_litro = self.datos["config"]["km_total"] / totales["litros_total"]
        else:
            km_por_litro = 0.0

        costo_por_km = (gasto_mes / km_mes) if km_mes > 0 else 0.0

        return {
            "km_por_litro": round(km_por_litro, 2),
            "costo_por_km": round(costo_por_km, 2),
            "km_mes": round(km_mes, 2),
            "litros_mes": litros_mes,
            "gasto_mes": gasto_mes,
        }
