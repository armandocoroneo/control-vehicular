from datetime import datetime
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


class PanelNotas(BoxLayout):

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
                text="REGISTRO DE MANTENIMIENTO",
                font_size=26,
                bold=True,
                color=(1, 0.9, 0.4, 1),
                size_hint_y=None,
                height=40,
            )
        )

        self.input_nota = TextInput(
            hint_text="Escribe aquí: cambio de aceite, revisión, gasto...",
            font_size=18,
            size_hint_y=None,
            height=105,
            padding=[15, 12],
            background_color=(0.15, 0.16, 0.22, 0.9),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.6, 0.65, 0.7, 1),
        )
        self.add_widget(self.input_nota)

        fila_botones = BoxLayout(size_hint_y=None, height=55, spacing=20)

        btn_guardar = Button(
            text="GUARDAR NOTA",
            font_size=20,
            bold=True,
            background_color=(0.1, 0.5, 0.7, 1),
            color=(1, 1, 1, 1),
        )
        btn_guardar.bind(on_press=self.guardar_nota)
        fila_botones.add_widget(btn_guardar)

        btn_borrar = Button(
            text="BORRAR ÚLTIMA",
            font_size=18,
            bold=True,
            size_hint_x=0.45,
            background_color=(0.65, 0.2, 0.2, 1),
            color=(1, 1, 1, 1),
        )
        btn_borrar.bind(on_press=self.borrar_ultima)
        fila_botones.add_widget(btn_borrar)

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

        # Contenedor con scroll para el historial
        scroll = ScrollView()
        self.lbl_historial = Label(
            text="Historial vacío",
            font_size=17,
            color=(0.7, 0.7, 0.7, 1),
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

        self.cargar_notas()

    def guardar_nota(self, instance):
        texto = self.input_nota.text.strip()
        if not texto:
            return

        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
        if "notas" not in self.control.datos:
            self.control.datos["notas"] = []

        self.control.datos["notas"].insert(0, {"fecha": fecha, "texto": texto})
        self.control.guardar()

        self.input_nota.text = ""
        self.cargar_notas()

    def borrar_ultima(self, instance):
        notas = self.control.datos.get("notas", [])
        if notas:
            notas.pop(0)
            self.control.guardar()
            self.cargar_notas()

    def cargar_notas(self):
        notas = self.control.datos.get("notas", [])
        if not notas:
            self.lbl_historial.text = "Historial vacío"
            self.lbl_historial.color = (0.6, 0.6, 0.6, 1)
        else:
            lineas = []
            for n in notas:
                lineas.append(f"• [{n['fecha']}]  {n['texto']}")
            self.lbl_historial.text = "\n\n".join(lineas)
            self.lbl_historial.color = (0.92, 0.92, 0.92, 1)

    def actualizar_fondo(self, *args):
        self.fondo_negro.pos = self.pos
        self.fondo_negro.size = self.size
        self.fondo.pos = self.pos
        self.fondo.size = self.size
