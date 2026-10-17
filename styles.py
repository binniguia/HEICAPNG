import ttkbootstrap as ttk

COLOR_ORANGE = "#FF4F00"
COLOR_YELLOW = "#FFC247"
COLOR_SUCCESS = "#26734D"
COLOR_WARNING = "#8A6200"
COLOR_ERROR = "#B3312D"
COLOR_PAPER = "#F6EEDD"
COLOR_CHARCOAL = "#282624"
COLOR_GRAY = "#AAA198"
COLOR_CTA_FILL = "#F9CEB6"


def configure_styles():
    style = ttk.Style()
    style.configure("Paper.TFrame", background=COLOR_PAPER)
    style.configure("Paper.TLabel", background=COLOR_PAPER, foreground=COLOR_CHARCOAL, font=("Segoe UI", 11))
    style.configure("Secondary.TLabel", background=COLOR_PAPER, foreground="#746E68", font=("Segoe UI", 10))
    style.configure("ActionCaption.TLabel", background=COLOR_PAPER, foreground=COLOR_CHARCOAL, font=("Segoe UI", 10))
    style.configure("Footer.TLabel", background=COLOR_PAPER, foreground="#746E68", font=("Segoe UI", 10))
    style.configure("Title.TLabel", background=COLOR_PAPER, foreground=COLOR_ORANGE, font=("Segoe UI", 32, "bold"))
    style.configure("DialogTitle.TLabel", background=COLOR_PAPER, foreground=COLOR_CHARCOAL, font=("Segoe UI", 16, "bold"))
    for name, background, foreground in (("Action.TButton", COLOR_YELLOW, COLOR_CHARCOAL), ("Support.TButton", COLOR_ORANGE, COLOR_PAPER)):
        style.configure(name, background=background, foreground=foreground, bordercolor=background,
                        padding=(8, 14), font=("Segoe UI", 10), anchor="center", justify="center")
        style.map(name, background=[("disabled", "#DEDAD4"), ("pressed", background), ("active", background)],
                  foreground=[("disabled", COLOR_GRAY), ("!disabled", foreground)],
                  bordercolor=[("disabled", "#DEDAD4"), ("!disabled", background)])
    style.configure("Main.TButton", padding=(12, 8))
    style.configure("Fire.Horizontal.TProgressbar", background=COLOR_ORANGE, troughcolor="#DEDAD4", thickness=16)
    style.configure("Heading.TLabel", background=COLOR_PAPER, foreground=COLOR_CHARCOAL, font=("Segoe UI", 13, "bold"))
    for name, background in (("Folder", "#E1DDD8"), ("CTA", "#F5E2CC"), ("Success", "#DFE8D9"), ("Warning", "#F0E4C5"), ("Error", "#F1D8D0")):
        style.configure(f"{name}.TFrame", background=background)
        style.configure(f"{name}.TLabel", background=background, foreground=COLOR_CHARCOAL, font=("Segoe UI", 10))
        style.configure(f"{name}Heading.TLabel", background=background, foreground=COLOR_CHARCOAL, font=("Segoe UI", 12, "bold"))
        style.configure(f"{name}Icon.TLabel", background=background, foreground={"Success": COLOR_SUCCESS, "Warning": COLOR_WARNING, "Error": COLOR_ERROR}.get(name, COLOR_CHARCOAL), font=("Segoe UI Symbol", 24))
        style.configure(f"{name}Link.TLabel", background=background, foreground=COLOR_CHARCOAL, font=("Segoe UI", 10, "underline"))
    style.configure("CTA.TFrame", background=COLOR_CTA_FILL)
    style.configure("CTA.TLabel", background=COLOR_CTA_FILL, foreground=COLOR_CHARCOAL)
    style.configure("CTAHeading.TLabel", background=COLOR_CTA_FILL, foreground=COLOR_CHARCOAL)
    style.configure("ConflictTitle.TLabel", background=COLOR_PAPER, foreground=COLOR_CHARCOAL, font=("Segoe UI", 14, "bold"))
    style.configure("Conflict.TLabel", background=COLOR_PAPER, foreground=COLOR_CHARCOAL, font=("Segoe UI", 11))
    style.configure("ConflictBold.TLabel", background=COLOR_PAPER, foreground=COLOR_CHARCOAL, font=("Segoe UI", 11, "bold"))
    style.configure("Conflict.TCheckbutton", background=COLOR_PAPER, foreground=COLOR_CHARCOAL, font=("Segoe UI", 11, "bold"))
    style.map("Conflict.TCheckbutton", background=[("active", COLOR_PAPER), ("!active", COLOR_PAPER)])
    style.configure("Conflict.TButton", font=("Segoe UI", 11), padding=(10, 7))

    for name, color in (("Success", COLOR_SUCCESS), ("Warning", COLOR_WARNING), ("Error", COLOR_ERROR)):
        style.configure(f"{name}Heading.TLabel", foreground=color)
