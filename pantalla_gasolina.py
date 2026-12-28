from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

class PanelCombustible(BoxLayout):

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

        self.bind(pos=self._actualizar_fondo, size=self._actualizar_fondo)

        self.add_widget(
            Label(
                text="CARGA DE COMBUSTIBLE",
                font_size=26,
                bold=True,
                color=(1, 0.9, 0.4, 1),
                size_hint_y=None,
                height=40,
            )
        )

        fila_precio = BoxLayout(size_hint_y=None, height=60, spacing=20)
        fila_precio.add_widget(
            Label(
                text="PRECIO POR LITRO (Bs):",
                font_size=20,
                color=(1, 1, 1, 1),
                bold=True,
            )
        )
        self.input_precio = TextInput(
            text=str(self.control.datos["config"]["precio_litro"]),
            font_size=26,
            size_hint_x=0.35,
            multiline=False,
            input_filter="float",
            halign="center",
            padding=[10, 12],
            background_color=(0.95, 0.92, 0.75, 1),
            foreground_color=(0, 0, 0, 1),
        )
        self.input_precio.bind(text=self.recalcular)
        fila_precio.add_widget(self.input_precio)
        self.add_widget(fila_precio)

        self.add_widget(
            Label(
                text="-" * 75,
                font_size=14,
                color=(0.3, 0.5, 0.6, 1),
                size_hint_y=None,
                height=20,
            )
        )

        fila_dinero = BoxLayout(size_hint_y=None, height=60, spacing=20)
        fila_dinero.add_widget(
            Label(
                text="MONTO PAGADO (Bs):",
                font_size=20,
                color=(1, 1, 1, 1),
                bold=True,
            )
        )
        self.input_pagado = TextInput(
            text="0.00",
            font_size=26,
            size_hint_x=0.35,
            multiline=False,
            input_filter="float",
            halign="center",
            padding=[10, 12],
            background_color=(0.95, 0.92, 0.75, 1),
            foreground_color=(0, 0, 0, 1),
        )
        self.input_pagado.bind(text=self.recalcular)
        fila_dinero.add_widget(self.input_pagado)
        self.add_widget(fila_dinero)

        self.add_widget(
            Label(
                text="-" * 75,
                font_size=14,
                color=(0.3, 0.5, 0.6, 1),
                size_hint_y=None,
                height=20,
            )
        )

        self.lbl_litros = Label(
            text="LITROS: 0.00 L", font_size=36, bold=True, color=(0.3, 1, 0.5, 1)
        )
        self.add_widget(self.lbl_litros)

        fila_botones = BoxLayout(size_hint_y=None, height=65, spacing=20)

        btn_guardar = Button(
            text="REGISTRAR CARGA",
            font_size=22,
            bold=True,
            background_color=(0.1, 0.6, 0.3, 1),
            color=(1, 1, 1, 1),
        )
        btn_guardar.bind(on_press=self.guardar_carga)
        fila_botones.add_widget(btn_guardar)

        btn_deshacer = Button(
            text="DESHACER",
            font_size=18,
            bold=True,
            size_hint_x=0.4,
            background_color=(0.65, 0.2, 0.2, 1),
            color=(1, 1, 1, 1),
        )
        btn_deshacer.bind(on_press=self.deshacer_carga)
        fila_botones.add_widget(btn_deshacer)

        self.add_widget(fila_botones)

        self.add_widget(
            Label(
                text="-" * 75,
                font_size=14,
                color=(0.3, 0.5, 0.6, 1),
                size_hint_y=None,
                height=20,
            )
        )

        fila_est = BoxLayout(spacing=25)

        col1 = BoxLayout(orientation="vertical", spacing=6)
        col1.add_widget(
            Label(
                text="ESTE MES",
                font_size=18,
                bold=True,
                color=(1, 0.9, 0.5, 1),
            )
        )
        self.lbl_mes_g = Label(text="0.00 Bs", font_size=16, color=(1, 1, 1, 1))
        self.lbl_mes_l = Label(
            text="0.00 L", font_size=16, color=(0.7, 0.9, 0.7, 1)
        )
        col1.add_widget(self.lbl_mes_g)
        col1.add_widget(self.lbl_mes_l)
        fila_est.add_widget(col1)

        col2 = BoxLayout(orientation="vertical", spacing=6)
        col2.add_widget(
            Label(
                text="ESTE AÑO",
                font_size=18,
                bold=True,
                color=(0.5, 0.8, 1, 1),
            )
        )
        self.lbl_anio_g = Label(
            text="0.00 Bs", font_size=16, color=(1, 1, 1, 1)
        )
        self.lbl_anio_l = Label(
            text="0.00 L", font_size=16, color=(0.7, 0.9, 0.7, 1)
        )
        col2.add_widget(self.lbl_anio_g)
        col2.add_widget(self.lbl_anio_l)
        fila_est.add_widget(col2)

        col3 = BoxLayout(orientation="vertical", spacing=6)
        col3.add_widget(
            Label(
                text="HISTÓRICO",
                font_size=18,
                bold=True,
                color=(0.7, 0.9, 0.7, 1),
            )
        )
        self.lbl_total_g = Label(
            text="0.00 Bs", font_size=16, color=(1, 1, 1, 1)
        )
        self.lbl_total_l = Label(
            text="0.00 L", font_size=16, color=(0.7, 0.9, 0.7, 1)
        )
        col3.add_widget(self.lbl_total_g)
        col3.add_widget(self.lbl_total_l)
        fila_est.add_widget(col3)

        self.add_widget(fila_est)
        self.actualizar_estadisticas()

    def _actualizar_fondo(self, instance, valor):
        self.fondo_negro.pos = self.pos
        self.fondo_negro.size = self.size
        self.fondo.pos = self.pos
        self.fondo.size = self.size

    def recalcular(self, *args):
        try:
            precio = (
                float(self.input_precio.text) if self.input_precio.text else 0
            )
            pagado = (
                float(self.input_pagado.text) if self.input_pagado.text else 0
            )
            self.control.datos["config"]["precio_litro"] = precio
            self.control.guardar()
            litros = pagado / precio if precio > 0 else 0
            self.lbl_litros.text = f"LITROS: {litros:.2f} L"
        except:
            self.lbl_litros.text = "LITROS: -- L"

    def guardar_carga(self, instance):
        try:
            pagado = (
                float(self.input_pagado.text) if self.input_pagado.text else 0
            )
            if pagado <= 0:
                self.lbl_litros.text = "Ingresa el monto pagado"
                return
            self.control.registrar_carga(pagado)
            self.input_pagado.text = "0.00"
            self.lbl_litros.text = "¡REGISTRADO!"
            Clock.schedule_once(lambda dt: self.recalcular(), 2)
            self.actualizar_estadisticas()
        except Exception as e:
            self.lbl_litros.text = f"Error: {e}"

    def deshacer_carga(self, instance):
        if self.control.eliminar_ultima_carga():
            self.lbl_litros.text = "ÚLTIMA CARGA BORRADA"
            self.lbl_litros.color = (1, 0.6, 0.3, 1)
            self.actualizar_estadisticas()
            Clock.schedule_once(self._restaurar_label, 2)
        else:
            self.lbl_litros.text = "No hay cargas para borrar"

    def _restaurar_label(self, dt):
        self.lbl_litros.color = (0.3, 1, 0.5, 1)
        self.recalcular()

    def actualizar_estadisticas(self):
        t = self.control.obtener_totales()
        self.lbl_mes_g.text = f"{t['gasto_mes']:,} Bs"
        self.lbl_mes_l.text = f"{t['litros_mes']:,} L"
        self.lbl_anio_g.text = f"{t['gasto_anio']:,} Bs"
        self.lbl_anio_l.text = f"{t['litros_anio']:,} L"
        self.lbl_total_g.text = f"{t['gasto_total']:,} Bs"
        self.lbl_total_l.text = f"{t['litros_total']:,} L"
