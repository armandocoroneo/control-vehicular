import time
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput


class PanelDistancia(BoxLayout):

    def __init__(self, control, **kwargs):
        super().__init__(**kwargs)
        self.control = control
        self.orientation = "vertical"
        self.padding = [40, 25]
        self.spacing = 20

        self.distancia_inicial = 0.0
        self.tiempo_inicio = None
        self.confirmando_fin = False
        self._evento_reset_fin = None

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
                text="CONTROL DE DISTANCIA",
                font_size=26,
                bold=True,
                color=(0.5, 0.9, 1, 1),
                size_hint_y=None,
                height=45,
            )
        )

        self.lbl_estado = Label(
            text="Listo para iniciar",
            font_size=20,
            color=(0.7, 0.7, 0.7, 1),
            size_hint_y=None,
            height=35,
        )
        self.add_widget(self.lbl_estado)

        fila_inicial = BoxLayout(size_hint_y=None, height=55, spacing=20)
        fila_inicial.add_widget(
            Label(
                text="KILOMETRAJE INICIAL:",
                font_size=18,
                color=(1, 1, 1, 1),
                bold=True,
            )
        )
        self.input_inicial = TextInput(
            text=f"{self.control.datos['config']['km_total']:.2f}",
            font_size=24,
            multiline=False,
            input_filter="float",
            halign="center",
            padding=[10, 12],
            background_color=(0.95, 0.92, 0.75, 1),
            foreground_color=(0, 0, 0, 1),
        )
        fila_inicial.add_widget(self.input_inicial)
        self.add_widget(fila_inicial)

        self.lbl_recorrido = Label(
            text="0.00 km", font_size=72, bold=True, color=(0.3, 1, 0.5, 1)
        )
        self.add_widget(self.lbl_recorrido)

        self.add_widget(
            Label(
                text="Distancia recorrida",
                font_size=18,
                color=(0.8, 0.8, 0.8, 1),
                size_hint_y=None,
                height=30,
            )
        )

        fila_botones = BoxLayout(size_hint_y=None, height=65, spacing=30)

        self.btn_iniciar = Button(
            text="INICIAR VIAJE",
            font_size=20,
            bold=True,
            background_color=(0.1, 0.6, 0.3, 1),
            color=(1, 1, 1, 1),
        )
        self.btn_iniciar.bind(on_press=self.iniciar_viaje)
        fila_botones.add_widget(self.btn_iniciar)

        self.btn_finalizar = Button(
            text="FINALIZAR",
            font_size=20,
            bold=True,
            background_color=(0.7, 0.2, 0.2, 1),
            color=(1, 1, 1, 1),
            disabled=True,
        )
        self.btn_finalizar.bind(on_press=self.finalizar_viaje)
        fila_botones.add_widget(self.btn_finalizar)

        self.add_widget(fila_botones)

        self.lbl_resumen = Label(
            text="", font_size=19, color=(1, 0.9, 0.4, 1), halign="center"
        )
        self.add_widget(self.lbl_resumen)

        Clock.schedule_interval(self.actualizar_distancia, 0.5)

    def iniciar_viaje(self, instance):
        try:
            self.distancia_inicial = (
                float(self.input_inicial.text)
                if self.input_inicial.text
                else self.control.datos["config"]["km_total"]
            )
            if self.distancia_inicial < 0:
                self.lbl_estado.text = "Ingresa un valor válido"
                return

            self.control.distancia_viaje_actual = 0.0
            self.control.viaje_activo = True
            self.tiempo_inicio = time.time()
            self._resetear_confirmacion()

            self.lbl_estado.text = "VIAJE EN CURSO..."
            self.lbl_estado.color = (0.3, 1, 0.5, 1)
            self.input_inicial.disabled = True
            self.btn_iniciar.disabled = True
            self.btn_finalizar.disabled = False
            self.lbl_resumen.text = ""
            self.lbl_recorrido.text = "0.00 km"
        except:
            self.lbl_estado.text = "Ingresa un número válido"

    def finalizar_viaje(self, instance):
        # Primer toque: pedir confirmación
        if not self.confirmando_fin:
            self.confirmando_fin = True
            self.btn_finalizar.text = "¿SEGURO? TOCA OTRA VEZ"
            self.btn_finalizar.font_size = 17
            self.btn_finalizar.background_color = (0.95, 0.5, 0.1, 1)
            self._evento_reset_fin = Clock.schedule_once(
                self._resetear_confirmacion, 4
            )
            return

        # Segundo toque: detener definitivamente
        self._resetear_confirmacion()
        self.control.viaje_activo = False
        self.control.guardar()

        self.lbl_estado.text = "Viaje finalizado"
        self.lbl_estado.color = (1, 0.8, 0.3, 1)
        self.input_inicial.disabled = False
        self.btn_iniciar.disabled = False
        self.btn_finalizar.disabled = True

        distancia_total = self.control.distancia_viaje_actual
        llegada = self.distancia_inicial + distancia_total
        self.input_inicial.text = f"{llegada:.2f}"

        self.lbl_resumen.text = (
            f"Distancia total del viaje: {distancia_total:.2f} km\n"
            f"Desde: {self.distancia_inicial:.2f} km  ->  Llegada:"
            f" {llegada:.2f} km"
        )

    def _resetear_confirmacion(self, *args):
        if self._evento_reset_fin is not None:
            self._evento_reset_fin.cancel()
            self._evento_reset_fin = None
        self.confirmando_fin = False
        self.btn_finalizar.text = "FINALIZAR"
        self.btn_finalizar.font_size = 20
        self.btn_finalizar.background_color = (0.7, 0.2, 0.2, 1)

    def actualizar_distancia(self, dt):
        if self.control.viaje_activo:
            rec = self.control.distancia_viaje_actual
            self.lbl_recorrido.text = f"{rec:.2f} km"
        elif not self.input_inicial.focus and self.btn_finalizar.disabled:
            km_tot = self.control.datos["config"]["km_total"]
            if self.lbl_resumen.text == "":
                self.input_inicial.text = f"{km_tot:.2f}"

    def actualizar_fondo(self, *args):
        self.fondo_negro.pos = self.pos
        self.fondo_negro.size = self.size
        self.fondo.pos = self.pos
        self.fondo.size = self.size
