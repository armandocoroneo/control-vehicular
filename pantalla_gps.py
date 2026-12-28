from kivy.clock import Clock, mainthread
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.utils import platform

class PanelGPS(BoxLayout):

    def __init__(self, control, **kwargs):
        super().__init__(**kwargs)
        self.control = control
        self.orientation = "vertical"
        self.padding = 40
        self.spacing = 25

        with self.canvas.before:
            Color(0, 0, 0, 1)
            self.fondo_negro = Rectangle(pos=self.pos, size=self.size)
            Color(1, 1, 1, 0.15)
            self.fondo = Rectangle(
                pos=self.pos, size=self.size, source="fondo.jpg"
            )
        self.bind(pos=self._actualizar_fondo, size=self._actualizar_fondo)

        fila_gps = BoxLayout(size_hint_y=None, height=70, spacing=20)
        self.lbl_icono_gps = Label(
            text="GPS",
            font_size=28,
            bold=True,
            color=(1, 0.4, 0.4, 1),
            size_hint_x=0.25,
        )
        fila_gps.add_widget(self.lbl_icono_gps)

        self.lbl_estado = Label(
            text="BUSCANDO SATÉLITE...",
            font_size=26,
            bold=True,
            color=(1, 0.4, 0.4, 1),
            size_hint_x=0.75,
            halign="left",
        )
        self.lbl_estado.bind(
            width=lambda *x: setattr(
                self.lbl_estado, "text_size", (self.lbl_estado.width, None)
            )
        )
        fila_gps.add_widget(self.lbl_estado)
        self.add_widget(fila_gps)

        self.lbl_velocidad = Label(
            text="0", font_size=160, bold=True, color=(0.2, 1, 0.5, 1)
        )
        self.add_widget(self.lbl_velocidad)

        self.lbl_vel_texto = Label(
            text="km/h",
            font_size=30,
            color=(0.9, 0.9, 0.9, 1),
            size_hint_y=None,
            height=40,
        )
        self.add_widget(self.lbl_vel_texto)

        km_ini = self.control.datos["config"]["km_total"]
        self.lbl_km_total = Label(
            text=f"Kilómetros totales: {km_ini:,.2f} km",
            font_size=26,
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=45,
        )
        self.add_widget(self.lbl_km_total)

        self.iniciar_gps_real()
        Clock.schedule_interval(self.actualizar, 1)

    def _actualizar_fondo(self, instance, valor):
        self.fondo_negro.pos = self.pos
        self.fondo_negro.size = self.size
        self.fondo.pos = self.pos
        self.fondo.size = self.size

    def iniciar_gps_real(self):
        try:
            if platform == "android":
                from android.permissions import Permission, request_permissions

                request_permissions([
                    Permission.ACCESS_FINE_LOCATION,
                    Permission.ACCESS_COARSE_LOCATION,
                ])

            from plyer import gps

            gps.configure(
                on_location=self._on_location, on_status=self._on_status
            )
            gps.start(minTime=1000, minDistance=1)
        except Exception:
            self.lbl_estado.text = "DESCONECTADO"

    @mainthread
    def _on_location(self, **kwargs):
        lat = kwargs.get("lat")
        lon = kwargs.get("lon")
        speed = kwargs.get("speed")
        if lat is not None and lon is not None:
            self.control.actualizar_posicion_gps(lat, lon, speed)

    @mainthread
    def _on_status(self, stype, status):
        if "provider-disabled" in str(status):
            self.control.gps_conectado = False
            self.lbl_estado.text = "GPS APAGADO"

    def actualizar(self, dt):
        if self.control.gps_conectado:
            self.lbl_icono_gps.color = (0.2, 1, 0.5, 1)
            self.lbl_estado.text = "CONECTADO"
            self.lbl_estado.color = (0.2, 1, 0.5, 1)
        else:
            self.lbl_icono_gps.color = (1, 0.4, 0.4, 1)
            if self.lbl_estado.text != "GPS APAGADO":
                self.lbl_estado.text = "DESCONECTADO"
            self.lbl_estado.color = (1, 0.4, 0.4, 1)

        self.lbl_velocidad.text = str(self.control.velocidad)
        km_tot = self.control.datos["config"]["km_total"]
        self.lbl_km_total.text = f"Kilómetros totales: {km_tot:,.2f} km"
