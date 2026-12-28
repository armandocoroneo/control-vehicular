from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView


class PanelReporte(BoxLayout):

    def __init__(self, control, **kwargs):
        super().__init__(**kwargs)
        self.control = control
        self.orientation = "vertical"
        self.padding = [40, 20]
        self.spacing = 15

        # Fondo oscuro con imagen tenue uniforme
        with self.canvas.before:
            Color(0, 0, 0, 1)
            self.fondo_negro = Rectangle(pos=self.pos, size=self.size)
            Color(1, 1, 1, 0.15)
            self.fondo = Rectangle(
                pos=self.pos, size=self.size, source="fondo.jpg"
            )

        self.bind(pos=self.actualizar_fondo, size=self.actualizar_fondo)

        self.add_widget(
            Label(
                text="REPORTE DE RENDIMIENTO",
                font_size=26,
                bold=True,
                color=(0.5, 0.9, 1, 1),
                size_hint_y=None,
                height=40,
            )
        )

        # Bloque protagonista: RENDIMIENTO km/L
        caja_kml = BoxLayout(
            orientation="vertical", size_hint_y=None, height=130, spacing=5
        )
        caja_kml.add_widget(
            Label(
                text="RENDIMIENTO PROMEDIO",
                font_size=18,
                bold=True,
                color=(0.85, 0.85, 0.85, 1),
                size_hint_y=None,
                height=25,
            )
        )
        self.lbl_kml = Label(
            text="0.00 km/L",
            font_size=64,
            bold=True,
            color=(0.2, 1, 0.5, 1),
        )
        caja_kml.add_widget(self.lbl_kml)
        self.add_widget(caja_kml)

        # Fila secundaria: Costo por km, Km del mes y Gasto del mes
        fila_metricas = BoxLayout(size_hint_y=None, height=85, spacing=20)

        col_costo = BoxLayout(orientation="vertical", spacing=4)
        col_costo.add_widget(
            Label(
                text="COSTO POR KM",
                font_size=16,
                bold=True,
                color=(1, 0.9, 0.4, 1),
            )
        )
        self.lbl_costo_km = Label(
            text="0.00 Bs/km", font_size=22, bold=True, color=(1, 1, 1, 1)
        )
        col_costo.add_widget(self.lbl_costo_km)
        fila_metricas.add_widget(col_costo)

        col_km = BoxLayout(orientation="vertical", spacing=4)
        col_km.add_widget(
            Label(
                text="RECORRIDO MES",
                font_size=16,
                bold=True,
                color=(0.5, 0.85, 1, 1),
            )
        )
        self.lbl_km_mes = Label(
            text="0.00 km", font_size=22, bold=True, color=(1, 1, 1, 1)
        )
        col_km.add_widget(self.lbl_km_mes)
        fila_metricas.add_widget(col_km)

        col_litros = BoxLayout(orientation="vertical", spacing=4)
        col_litros.add_widget(
            Label(
                text="LITROS MES",
                font_size=16,
                bold=True,
                color=(0.7, 0.95, 0.7, 1),
            )
        )
        self.lbl_litros_mes = Label(
            text="0.00 L", font_size=22, bold=True, color=(1, 1, 1, 1)
        )
        col_litros.add_widget(self.lbl_litros_mes)
        fila_metricas.add_widget(col_litros)

        self.add_widget(fila_metricas)

        self.add_widget(
            Label(
                text="-" * 75,
                font_size=14,
                color=(0.3, 0.5, 0.6, 1),
                size_hint_y=None,
                height=18,
            )
        )

        self.add_widget(
            Label(
                text="ÚLTIMAS CARGAS Y MANTENIMIENTOS",
                font_size=16,
                bold=True,
                color=(1, 0.9, 0.5, 1),
                size_hint_y=None,
                height=25,
            )
        )

        # Historial combinado con scroll
        scroll = ScrollView()
        self.lbl_historial = Label(
            text="Sin registros aún",
            font_size=16,
            color=(0.9, 0.9, 0.9, 1),
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        self.lbl_historial.bind(
            width=lambda *x: setattr(
                self.lbl_historial, "text_size", (self.lbl_historial.width, None)
            ),
            texture_size=lambda *x: setattr(
                self.lbl_historial, "height", self.lbl_historial.texture_size[1]
            ),
        )
        scroll.add_widget(self.lbl_historial)
        self.add_widget(scroll)

        Clock.schedule_interval(self.actualizar_reporte, 2)
        self.actualizar_reporte()

    def actualizar_reporte(self, *args):
        rep = self.control.obtener_reporte()

        self.lbl_kml.text = f"{rep['km_por_litro']:.2f} km/L"
        self.lbl_costo_km.text = f"{rep['costo_por_km']:.2f} Bs/km"
        self.lbl_km_mes.text = f"{rep['km_mes']:.2f} km"
        self.lbl_litros_mes.text = f"{rep['litros_mes']:.2f} L"

        lineas = []
        for c in reversed(self.control.datos.get("combustible", [])[-5:]):
            lineas.append(
                f"[GASOLINA] {c['fecha']}  ->  {c['monto']} Bs ({c['litros']:.2f} L)"
            )

        for n in self.control.datos.get("notas", [])[:5]:
            texto_nota = n.get("texto") or n.get("contenido") or ""
            lineas.append(f"[NOTA] {n['fecha']}  ->  {texto_nota}")

        if lineas:
            self.lbl_historial.text = "\n".join(lineas)
        else:
            self.lbl_historial.text = "Sin cargas ni notas registradas aún"

    def actualizar_fondo(self, *args):
        self.fondo_negro.pos = self.pos
        self.fondo_negro.size = self.size
        self.fondo.pos = self.pos
        self.fondo.size = self.size
