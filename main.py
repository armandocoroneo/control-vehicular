from datos import ControlVehiculo
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from pantalla_distancia import PanelDistancia
from pantalla_gasolina import PanelCombustible
from pantalla_gps import PanelGPS
from pantalla_notas import PanelNotas
from pantalla_reporte import PanelReporte

Window.size = (900, 550)


class AppVehiculo(App):

    def build(self):
        self.title = "CONTROL VEHICULAR"
        self.control = ControlVehiculo()

        panel = TabbedPanel()
        panel.do_default_tab = False

        tab_gps = TabbedPanelItem(text="GPS")
        tab_gps.add_widget(PanelGPS(self.control))
        panel.add_widget(tab_gps)

        tab_gas = TabbedPanelItem(text="COMBUSTIBLE")
        tab_gas.add_widget(PanelCombustible(self.control))
        panel.add_widget(tab_gas)

        tab_dist = TabbedPanelItem(text="DISTANCIA")
        tab_dist.add_widget(PanelDistancia(self.control))
        panel.add_widget(tab_dist)

        tab_notas = TabbedPanelItem(text="NOTAS")
        tab_notas.add_widget(PanelNotas(self.control))
        panel.add_widget(tab_notas)

        tab_rep = TabbedPanelItem(text="REPORTE")
        tab_rep.add_widget(PanelReporte(self.control))
        panel.add_widget(tab_rep)

        Clock.schedule_once(lambda dt: panel.switch_to(tab_gps), 0)

        return panel


if __name__ == "__main__":
    AppVehiculo().run()
