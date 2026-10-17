import webbrowser

import ttkbootstrap as ttk

from styles import (
    COLOR_PAPER,
    COLOR_CHARCOAL,
)


LICENSE_URL = (
    "https://polyformproject.org/licenses/noncommercial/1.0.0"
)


def open_license_url():
    """
    Abre la licencia oficial de PolyForm en el navegador.
    """

    webbrowser.open(LICENSE_URL)


def show_license_info(parent):
    """
    Muestra la ventana de licencia y créditos.
    """

    window = ttk.Toplevel(parent)

    window.title("Licencia y créditos")
    window.transient(parent)
    window.resizable(False, False)

    window.configure(
        background=COLOR_PAPER
    )

    container = ttk.Frame(
        window,
        style="Paper.TFrame",
        padding=30
    )

    container.pack(
        fill="both",
        expand=True
    )

    # -----------------------------------------------------
    # TÍTULO
    # -----------------------------------------------------

    ttk.Label(
        container,
        text="HEICAPNG",
        style="DialogTitle.TLabel"
    ).pack(
        pady=(0, 5)
    )

    ttk.Label(
        container,
        text="Copyright © 2026 BinniGuía",
        style="Paper.TLabel"
    ).pack(
        pady=(0, 25)
    )

    # -----------------------------------------------------
    # LICENCIA DEL SOFTWARE
    # -----------------------------------------------------

    ttk.Label(
        container,
        text=(
            "HEICAPNG se distribuye bajo la"
        ),
        style="Paper.TLabel",
        justify="center"
    ).pack(
        pady=5
    )

    license_link = ttk.Label(
        container,
        text="PolyForm Noncommercial License 1.0.0 ↗",
        style="Paper.TLabel",
        foreground=COLOR_CHARCOAL,
        font=("Segoe UI", 11, "underline"),
        cursor="hand2",
        takefocus=True,
    )
    license_link.pack(pady=(0, 5))
    license_link.bind("<Button-1>", lambda event: open_license_url())
    license_link.bind("<Return>", lambda event: open_license_url())
    license_link.bind("<space>", lambda event: open_license_url())

    ttk.Label(
        container,
        text=(
            "Puedes usar, modificar y redistribuir el software\n"
            "para los fines permitidos por esta licencia.\n"
            "El uso comercial no está autorizado."
        ),
        style="Secondary.TLabel",
        justify="center"
    ).pack(
        pady=15
    )

    ttk.Separator(
        container
    ).pack(
        fill="x",
        pady=15
    )

    # -----------------------------------------------------
    # IDENTIDAD BINNIGUÍA
    # -----------------------------------------------------

    ttk.Label(
        container,
        text=(
            "El nombre BinniGuía, su logotipo y su identidad visual\n"
            "no forman parte de la licencia del software.\n\n"
            "Las versiones modificadas o redistribuidas deben retirar\n"
            "la identidad BinniGuía salvo autorización expresa."
        ),
        style="Secondary.TLabel",
        justify="center"
    ).pack(
        pady=5
    )

