"""Page Objects para as telas principais do SEI 4.x."""

from sei_automation.pages.controle_page import ControleProcessosPage
from sei_automation.pages.iniciar_processo_page import IniciarProcessoPage
from sei_automation.pages.login_page import LoginPage
from sei_automation.pages.pesquisa_page import PesquisaPage
from sei_automation.pages.processo_page import ProcessoPage

__all__ = [
    "LoginPage",
    "ControleProcessosPage",
    "IniciarProcessoPage",
    "ProcessoPage",
    "PesquisaPage",
]
