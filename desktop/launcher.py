"""Aplicativo Windows autônomo para o Pipeline de Dados Educacionais.

O executável empacotado usa este mesmo arquivo em dois modos: interface gráfica
e worker. O worker permite que os scripts do projeto sejam executados com o
runtime embutido no executável, sem exigir Python ou VS Code no computador.
"""
from __future__ import annotations

import csv
import json
import os
import runpy
import subprocess
import sys
import threading
import traceback
import webbrowser
from datetime import datetime, timezone
from pathlib import Path
from queue import Empty, Queue
from typing import Any
from urllib.parse import urlencode

try:
    import tkinter as tk
    from tkinter import messagebox, ttk
except ModuleNotFoundError:  # Permite executar o worker em ambientes mínimos.
    tk = None
    messagebox = None
    ttk = None


APP_NAME = "Pipeline de Dados Educacionais"
APP_VERSION = "1.2.4"
GITHUB_URL = "https://github.com/miltonRafa/PipelineDadosEducacionais"
SUPPORT_EMAIL = "miltonrs.dev@gmail.com"
WORKER_FLAG = "--pipeline-worker"
PROJECT_ROOT_ENV = "PIPELINE_EDUCACIONAL_ROOT"
PBIX_RELATIVE = Path("powerbi/pbix/analise_indicadores_PND_oficial.pbix")
LAYER_TOTALS = {"Raw": 1, "Bronze": 12, "Silver": 10, "Gold": 13}


def project_root() -> Path:
    def has_pipeline(root: Path) -> bool:
        return (root / "src" / "pipeline.py").is_file()

    configured = os.environ.get(PROJECT_ROOT_ENV)
    if configured and has_pipeline(Path(configured).resolve()):
        return Path(configured).resolve()
    if getattr(sys, "frozen", False):
        executable_root = Path(sys.executable).resolve().parent
        for candidate in (executable_root, executable_root.parent, executable_root.parent.parent):
            if has_pipeline(candidate):
                return candidate
        return executable_root
    return Path(__file__).resolve().parents[1]


def is_inside_project(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root)
        return True
    except ValueError:
        return False


def run_worker(script: str, arguments: list[str]) -> None:
    # O Python congelado pelo PyInstaller pode inicializar stdout/stderr com a
    # página ANSI do Windows mesmo quando o processo pai solicita UTF-8.
    # Reconfigure os streams no próprio worker antes de qualquer print.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    root = project_root()
    script_path = Path(script)
    if not script_path.is_absolute():
        script_path = root / script_path
    script_path = script_path.resolve()
    if not script_path.is_file() or not is_inside_project(script_path, root):
        raise RuntimeError(f"Script inválido para execução: {script_path}")

    current_directory = Path.cwd().resolve()
    execution_directory = (
        current_directory
        if is_inside_project(current_directory, root)
        else root
    )
    os.chdir(execution_directory)
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    script_directory = str(script_path.parent)
    if script_directory not in sys.path:
        sys.path.insert(0, script_directory)
    sys.argv = [str(script_path), *arguments]
    runpy.run_path(str(script_path), run_name="__main__")


def worker_requested() -> bool:
    if len(sys.argv) >= 3 and sys.argv[1] == WORKER_FLAG:
        run_worker(sys.argv[2], sys.argv[3:])
        return True

    # Quando src/pipeline.py chama sys.executable dentro do executável
    # congelado, o segundo argumento é o script Python que deve ser delegado.
    root = os.environ.get(PROJECT_ROOT_ENV)
    if getattr(sys, "frozen", False) and root and len(sys.argv) >= 2:
        candidate = Path(sys.argv[1])
        if candidate.suffix.lower() == ".py":
            run_worker(str(candidate), sys.argv[2:])
            return True
    return False


def timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


class PipelineApp(tk.Tk if tk is not None else object):
    def __init__(self) -> None:
        super().__init__()
        self.root_path = project_root()
        self.events: Queue[tuple[str, object]] = Queue()
        self.running = False
        self.current_output: list[str] = []
        self.last_error = ""
        self.last_error_report: Path | None = None
        self.active_layer: str | None = None
        self.execution_id: str | None = None
        self.layer_completed_counts = {layer: 0 for layer in LAYER_TOTALS}
        self.layer_totals = dict(LAYER_TOTALS)
        self.status = tk.StringVar(value="Pronto para iniciar.")
        self.location = tk.StringVar(value=f"Projeto local: {self.root_path}")
        self.report_location = tk.StringVar(value="Nenhum relatório gerado nesta sessão.")

        self.readiness = tk.StringVar(value="Verificando dados disponíveis...")
        self.page_title = tk.StringVar(value="Visão geral do projeto")
        self.progress_text = tk.StringVar(value="Aguardando execução")
        self.progress_value = tk.DoubleVar(value=0)
        self.progress_total = 0
        self.progress_completed = 0
        self.layer_states = {
            "Raw": tk.StringVar(value="Aguardando"),
            "Bronze": tk.StringVar(value="Aguardando"),
            "Silver": tk.StringVar(value="Aguardando"),
            "Gold": tk.StringVar(value="Aguardando"),
        }
        self.card_values: dict[str, tk.StringVar] = {}
        self.pages: dict[str, Any] = {}
        self.sidebar_buttons: dict[str, Any] = {}
        self.title(APP_NAME)
        self.geometry("1240x820")
        self.minsize(1000, 680)
        self.configure(bg="#FFFFFF")
        self._build_interface()
        self._create_pbix_shortcut_if_possible()
        self.after(100, self._consume_events)

    def _build_interface(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Modern.TButton", font=("Segoe UI", 10), padding=(12, 7), foreground="#243B53", background="#F8FAFC")
        style.map("Modern.TButton", background=[("active", "#D3E5FA"), ("pressed", "#C2D8EF"), ("disabled", "#EEF2F6")])
        style.configure("Primary.TButton", font=("Segoe UI", 11, "bold"), padding=(16, 10), foreground="#FFFFFF", background="#225E9B")
        style.map("Primary.TButton", background=[("active", "#174A7C"), ("disabled", "#A8B8C8")])
        style.configure("Sidebar.TButton", font=("Segoe UI", 10), padding=(12, 10), anchor="w", foreground="#243B53", background="#EDF2F7")
        style.map("Sidebar.TButton", background=[("active", "#D8E8FA"), ("disabled", "#EDF2F7")])
        style.configure("SelectedSidebar.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 10), anchor="w", foreground="#142C46", background="#D3E5FA")
        style.map("SelectedSidebar.TButton", background=[("active", "#C5DCF4")])
        style.configure("Modern.Horizontal.TProgressbar", troughcolor="#E7EEF6", background="#225E9B", thickness=9)

        self.action_buttons = []
        self.action_by_label = {}
        header = tk.Frame(self, bg="#142C46", height=92)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="▣", bg="#142C46", fg="#FFFFFF", font=("Segoe UI Symbol", 28)).pack(side="left", padx=(26, 14))
        title_box = tk.Frame(header, bg="#142C46")
        title_box.pack(side="left", fill="y", pady=15)
        tk.Label(title_box, text=APP_NAME, bg="#142C46", fg="#FFFFFF", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(title_box, text="Data Engineering & Business Intelligence", bg="#142C46", fg="#C8D8E8", font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(header, text=f"v{APP_VERSION}", bg="#142C46", fg="#D5E3F2", font=("Segoe UI", 12)).pack(side="right", padx=28)

        body = tk.Frame(self, bg="#FFFFFF")
        body.pack(fill="both", expand=True)
        sidebar = tk.Frame(body, bg="#EDF2F7", width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        content = tk.Frame(body, bg="#FFFFFF")
        content.pack(side="left", fill="both", expand=True)
        self.content = content
        for name, icon in (("Visão geral", "▦"), ("Aquisição", "⇩"), ("Pipeline", "⌘"), ("Validações", "✓"), ("Power BI", "◒"), ("Relatórios", "▤"), ("GitHub", "◉")):
            button = ttk.Button(sidebar, text=f"  {icon}   {name}", style="Sidebar.TButton", command=lambda item=name: self._show_page(item))
            button.pack(fill="x", padx=14, pady=(18 if not self.sidebar_buttons else 2, 2))
            self.sidebar_buttons[name] = button

        self._create_pages(content)
        self._show_page("Visão geral")
        self._refresh_action_states()
        statusbar = tk.Frame(self, bg="#EDF2F7", height=30)
        statusbar.pack(fill="x", side="bottom")
        statusbar.pack_propagate(False)
        tk.Label(statusbar, text="Sistema disponivel", bg="#EDF2F7", fg="#237A43", font=("Segoe UI", 9)).pack(side="left", padx=14)
        tk.Label(statusbar, text="Fontes oficiais - INEP", bg="#EDF2F7", fg="#64748B", font=("Segoe UI", 9)).pack(side="right", padx=14)

    def _create_pages(self, parent: Any) -> None:
        for name in ("Visão geral", "Aquisição", "Pipeline", "Validações", "Power BI", "Relatórios", "GitHub"):
            page = tk.Frame(parent, bg="#FFFFFF")
            self.pages[name] = page
        self._build_overview_page(self.pages["Visão geral"])
        self._build_action_page(self.pages["Aquisição"], "Aquisição", "Baixe e confira os insumos oficiais do INEP.", [("Baixar ou conferir dados", self.download_data)])
        self._build_action_page(self.pages["Pipeline"], "Pipeline", "Execute as etapas de processamento usando os dados Raw disponíveis.", [("Executar pipeline completo", self.run_pipeline), ("Baixar dados e executar tudo", self.run_full_flow)])
        self._build_action_page(self.pages["Validações"], "Validações", "Os 19 controles de dados verificam as camadas reais; os testes automatizados do software são uma categoria distinta.", [("Validar publicação Gold", self.validate_gold)])
        self._build_action_page(self.pages["Power BI"], "Power BI", "Abra o arquivo PBIX oficial instalado no projeto.", [("Abrir painel Power BI", self.open_pbix)])
        self._build_action_page(self.pages["Relatórios"], "Relatórios", "Acesse os relatórios de validação e os registros de erro desta sessão.", [("Abrir último relatório", self.open_latest_report), ("Abrir relatório de erro", self.open_error_report)])
        self._build_github_page(self.pages["GitHub"])

    def _page_shell(self, page: Any, title: str, description: str) -> tk.Frame:
        top = tk.Frame(page, bg="#FFFFFF")
        top.pack(fill="x", padx=34, pady=(28, 16))
        tk.Label(top, text=title, bg="#FFFFFF", fg="#142C46", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(top, text=description, bg="#FFFFFF", fg="#64748B", font=("Segoe UI", 10), wraplength=850, justify="left").pack(anchor="w", pady=(6, 0))
        return top

    def _card(self, parent: Any, title: str, value: tk.StringVar, color: str = "#225E9B") -> tk.Frame:
        card = tk.Frame(parent, bg="#F8FAFC", height=76, highlightbackground="#D5DFEA", highlightthickness=1)
        card.pack_propagate(False)
        tk.Label(card, text=title, bg="#F8FAFC", fg="#64748B", font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(12, 0))
        tk.Label(card, textvariable=value, bg="#F8FAFC", fg=color, font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=16, pady=(2, 12))
        return card

    def _build_overview_page(self, page: Any) -> None:
        self._page_shell(page, "Visão geral do projeto", "Estado real dos insumos, camadas e execução local do pipeline.")
        cards = tk.Frame(page, bg="#FFFFFF")
        cards.pack(fill="x", padx=34)
        for index, (key, title, value) in enumerate((("raw", "Arquivos Raw", "0/0"), ("steps", "Etapas do pipeline", "36"), ("controls", "Controles de validação", "19"), ("parquet", "Parquets encontrados", "0"))):
            var = tk.StringVar(value=value)
            self.card_values[key] = var
            card = self._card(cards, title, var)
            card.grid(row=index // 2, column=index % 2, sticky="ew", padx=(0 if index % 2 == 0 else 10, 10 if index % 2 == 0 else 0), pady=(0, 10))
        cards.grid_columnconfigure(0, weight=1)
        cards.grid_columnconfigure(1, weight=1)
        flow_title = tk.Label(page, text="Fluxo de processamento", bg="#FFFFFF", fg="#142C46", font=("Segoe UI", 17, "bold"))
        flow_title.pack(anchor="w", padx=34, pady=(8, 8))
        flow = tk.Frame(page, bg="#FFFFFF")
        flow.pack(fill="x", padx=34)
        for index, (layer, color) in enumerate((("Raw", "#DCE7F3"), ("Bronze", "#F1DFD1"), ("Silver", "#E3E9F0"), ("Gold", "#FFF0B8"))):
            box = tk.Frame(flow, bg=color, highlightbackground="#AABACC", highlightthickness=1, height=80)
            box.grid(row=0, column=index * 2, sticky="ew", padx=(0, 8), pady=3)
            box.grid_propagate(False)
            tk.Label(box, text=layer, bg=color, fg="#142C46", font=("Segoe UI", 16, "bold")).pack(pady=(10, 0))
            tk.Label(box, textvariable=self.layer_states[layer], bg=color, fg="#64748B", font=("Segoe UI", 9)).pack()
            if index < 3:
                tk.Label(flow, text="→", bg="#FFFFFF", fg="#7C91A8", font=("Segoe UI", 22)).grid(row=0, column=index * 2 + 1)
        for column in (0, 2, 4, 6):
            flow.grid_columnconfigure(column, weight=1)
        primary = tk.Frame(page, bg="#FFFFFF")
        primary.pack(fill="x", padx=34, pady=(14, 8))
        self._action(primary, "Executar pipeline completo", self.run_pipeline, style="Primary.TButton")
        self._build_execution_panel(page)

    def _build_execution_panel(self, page: Any) -> None:
        panel = tk.Frame(page, bg="#F4F7FB", highlightbackground="#D5DFEA", highlightthickness=1)
        panel.pack(fill="both", expand=True, padx=34, pady=(4, 20))
        tk.Label(panel, text="Console de execução", bg="#F4F7FB", fg="#142C46", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(10, 0))
        ttk.Label(panel, textvariable=self.status, font=("Segoe UI", 10, "bold"), background="#F4F7FB").pack(anchor="w", padx=16, pady=(5, 0))
        ttk.Label(panel, textvariable=self.report_location, wraplength=850, background="#F4F7FB").pack(anchor="w", padx=16)
        progress_line = tk.Frame(panel, bg="#F4F7FB")
        progress_line.pack(fill="x", padx=16, pady=(9, 0))
        ttk.Progressbar(progress_line, variable=self.progress_value, maximum=100, style="Modern.Horizontal.TProgressbar").pack(side="left", fill="x", expand=True)
        ttk.Label(progress_line, textvariable=self.progress_text, background="#F4F7FB", width=28).pack(side="right", padx=(10, 0))
        output = tk.Frame(panel, bg="#FFFFFF", highlightbackground="#D5DFEA", highlightthickness=1)
        output.pack(fill="both", expand=True, padx=16, pady=10)
        self.console = tk.Text(output, height=8, wrap="word", state="disabled", font=("Consolas", 9), bg="#FFFFFF", fg="#243B53", relief="flat")
        scrollbar = ttk.Scrollbar(output, orient="vertical", command=self.console.yview)
        self.console.configure(yscrollcommand=scrollbar.set)
        self.console.pack(side="left", fill="both", expand=True, padx=8, pady=6)
        scrollbar.pack(side="right", fill="y")
        error_actions = tk.Frame(panel, bg="#F4F7FB")
        error_actions.pack(anchor="e", padx=16, pady=(0, 10))
        ttk.Button(error_actions, text="Copiar erro", style="Modern.TButton", command=self.copy_error).pack(side="left")
        ttk.Button(error_actions, text="Abrir relatório de erro", style="Modern.TButton", command=self.open_error_report).pack(side="left", padx=6)
        ttk.Button(error_actions, text="Enviar erro por e-mail", style="Modern.TButton", command=self.email_support).pack(side="left")

    def _build_action_page(self, page: Any, title: str, description: str, actions: list[tuple[str, Any]]) -> None:
        self._page_shell(page, title, description)
        box = tk.Frame(page, bg="#F4F7FB", highlightbackground="#D5DFEA", highlightthickness=1)
        box.pack(fill="x", padx=34, pady=8)
        for label, command in actions:
            self._action(box, label, command, style="Modern.TButton")
        ttk.Label(page, textvariable=self.readiness, wraplength=850).pack(anchor="w", padx=34, pady=12)
        if title == "Validações":
            panel = tk.Frame(page, bg="#F8FAFC", highlightbackground="#D5DFEA", highlightthickness=1)
            panel.pack(fill="x", padx=34, pady=6)
            tk.Label(panel, text="Controles de dados", bg="#F8FAFC", fg="#142C46", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(12, 6))
            tk.Label(panel, text="Raw  1    |    Bronze  6    |    Silver  5    |    Gold  6    |    Gold global  1    |    Total  19", bg="#F8FAFC", fg="#243B53", font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(0, 4))
            tk.Label(panel, text="Os controles verificam os dados reais processados. Eles não são os testes automatizados do software.", bg="#F8FAFC", fg="#64748B", font=("Segoe UI", 9), wraplength=850, justify="left").pack(anchor="w", padx=16, pady=(0, 12))
            tk.Label(page, text="Execução automatizada documentada: 181 testes e 228 subtestes aprovados (11/12/2026).", bg="#FFFFFF", fg="#64748B", font=("Segoe UI", 9)).pack(anchor="w", padx=34, pady=4)
        elif title == "Aquisição":
            panel = tk.Frame(page, bg="#F8FAFC", highlightbackground="#D5DFEA", highlightthickness=1)
            panel.pack(fill="x", padx=34, pady=6)
            tk.Label(panel, text="Insumos oficiais", bg="#F8FAFC", fg="#142C46", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(12, 4))
            tk.Label(panel, text="54 arquivos Raw previstos pelo manifesto docs/fontes_dados.csv", bg="#F8FAFC", fg="#243B53", font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(0, 4))
            tk.Label(panel, text="Fonte: Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira (INEP).", bg="#F8FAFC", fg="#64748B", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(0, 12))
        elif title == "Power BI":
            panel = tk.Frame(page, bg="#F8FAFC", highlightbackground="#D5DFEA", highlightthickness=1)
            panel.pack(fill="x", padx=34, pady=6)
            tk.Label(panel, text="Dashboard oficial", bg="#F8FAFC", fg="#142C46", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(12, 4))
            tk.Label(panel, text="7 páginas · 5 tabelas fato · 5 dimensões · 30 medidas DAX", bg="#F8FAFC", fg="#243B53", font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(0, 4))
            tk.Label(panel, text=str(PBIX_RELATIVE), bg="#F8FAFC", fg="#64748B", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(0, 12))
        elif title == "Relatórios":
            panel = tk.Frame(page, bg="#F8FAFC", highlightbackground="#D5DFEA", highlightthickness=1)
            panel.pack(fill="x", padx=34, pady=6)
            tk.Label(panel, text="Arquivos disponíveis", bg="#F8FAFC", fg="#142C46", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(12, 4))
            self.latest_report_text = tk.StringVar(value=self._latest_report_label())
            tk.Label(panel, textvariable=self.latest_report_text, bg="#F8FAFC", fg="#243B53", font=("Segoe UI", 10), wraplength=850, justify="left").pack(anchor="w", padx=16, pady=(0, 4))
            tk.Label(panel, text="Relatórios novos gerados pelo aplicativo: TXT UTF-8. Relatórios Markdown antigos continuam compatíveis.", bg="#F8FAFC", fg="#64748B", font=("Segoe UI", 9), wraplength=850, justify="left").pack(anchor="w", padx=16, pady=(0, 12))

    def _latest_report_label(self) -> str:
        report = self._latest_report()
        return f"Último relatório: {report.name}" if report else "Último relatório: nenhum arquivo encontrado."

    def _build_github_page(self, page: Any) -> None:
        self._page_shell(page, "GitHub", "Código-fonte, documentação, releases e evidências do projeto.")
        box = tk.Frame(page, bg="#F4F7FB", highlightbackground="#D5DFEA", highlightthickness=1)
        box.pack(fill="x", padx=34, pady=8)
        ttk.Label(box, text=GITHUB_URL, foreground="#225E9B", background="#F4F7FB", wraplength=850).pack(anchor="w", padx=18, pady=(18, 10))
        ttk.Button(box, text="Abrir repositório", style="Modern.TButton", command=lambda: webbrowser.open(GITHUB_URL)).pack(side="left", padx=(18, 6), pady=(0, 18))
        ttk.Button(box, text="Copiar endereço", style="Modern.TButton", command=lambda: self._copy(GITHUB_URL)).pack(side="left", pady=(0, 18))

    def _show_page(self, name: str) -> None:
        for page in self.pages.values():
            page.pack_forget()
        self.pages[name].pack(fill="both", expand=True)
        self.page_title.set(name)
        for item, button in self.sidebar_buttons.items():
            button.configure(style="SelectedSidebar.TButton" if item == name else "Sidebar.TButton", state="normal")

    def _action(self, parent: Any, label: str, command: Any, style: str = "Modern.TButton") -> None:
        button = ttk.Button(parent, text=label, command=command, style=style)
        if style == "Primary.TButton":
            button.pack(fill="x", expand=True, pady=2)
        else:
            button.pack(side="left", padx=(0, 7), pady=2)
        self.action_buttons.append(button)
        self.action_by_label.setdefault(label, []).append(button)

    def _copy(self, value: str) -> None:
        self.clipboard_clear()
        self.clipboard_append(value)
        self.status.set("Conteúdo copiado para a área de transferência.")

    def _parquet_count(self) -> int:
        data = self.root_path / "data"
        return sum(1 for path in data.rglob("*.parquet")) if data.is_dir() else 0

    def _layer_state(self, layer: str) -> str:
        if layer == "Raw":
            found, total = self._raw_readiness()
            return "Concluída" if total > 0 and found == total else "Aguardando"
        directory = self.root_path / "data" / layer.lower()
        return "Concluída" if self._has_artifact(directory) else "Aguardando"

    def _has_artifact(self, directory: Path) -> bool:
        return directory.is_dir() and any(
            path.is_file() and path.name != ".gitkeep"
            for path in directory.rglob("*")
        )

    def _persisted_layer_states(self) -> dict[str, str]:
        latest = self.root_path / "data" / "execucoes" / "ultima.json"
        if not latest.is_file():
            return {}
        try:
            record = json.loads(latest.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            return {}
        if record.get("comando") != "full":
            return {}
        work = Path(record.get("trabalho", ""))
        if not work.is_absolute():
            work = self.root_path / work
        directories = {
            "Raw": work / "data" / "raw",
            "Bronze": work / "data" / "bronze",
            "Silver": work / "data" / "silver",
            "Gold": (self.root_path / "data" / "gold") if record.get("estado") == "concluida" else work / "data" / "gold",
        }
        states = {layer: ("Concluída" if self._has_artifact(path) else "Aguardando") for layer, path in directories.items()}
        if record.get("estado") == "malsucedida":
            error = str(record.get("erro", "")).lower()
            for layer in directories:
                if layer.lower() in error:
                    states[layer] = "Falha"
        return states

    def _refresh_overview(self) -> None:
        found, total = self._raw_readiness()
        self.card_values.get("raw", tk.StringVar()).set(f"{found}/{total}")
        self.card_values.get("parquet", tk.StringVar()).set(str(self._parquet_count()))
        if not self.running:
            persisted = self._persisted_layer_states()
            for layer, state in self.layer_states.items():
                state.set(persisted.get(layer, self._layer_state(layer)))

    def _append(self, text: str) -> None:
        self.console.configure(state="normal")
        self.console.insert("end", text)
        self.console.see("end")
        self.console.configure(state="disabled")

    def _update_progress_from_line(self, line: str) -> None:
        if not self.running or self.progress_total <= 0:
            return
        if "[OK]" in line or (self.progress_total == 1 and "[APROVADO]" in line):
            self.progress_completed = min(self.progress_total, self.progress_completed + 1)
            self.progress_value.set(100 * self.progress_completed / self.progress_total)
            self.progress_text.set(f"{self.progress_completed}/{self.progress_total} etapas")

    def _set_active_layer_from_text(self, text: str) -> None:
        lowered = text.lower()
        for layer in ("Raw", "Bronze", "Silver", "Gold"):
            if lowered.startswith(layer.lower()) or f" {layer.lower()} " in lowered:
                self.active_layer = layer
                self.layer_states[layer].set("Em execução")
                break

    def _update_layer_from_output(self, line: str) -> None:
        lowered = line.lower()
        for layer in ("Raw", "Bronze", "Silver", "Gold"):
            if layer.lower() in lowered:
                self.active_layer = layer
                if "[ok]" in lowered:
                    self.layer_completed_counts[layer] += 1
                    if self.layer_completed_counts[layer] >= self.layer_totals.get(layer, 1):
                        self.layer_states[layer].set("Concluída")
                    else:
                        self.layer_states[layer].set("Em execução")
                elif "[aprovado]" in lowered and self.layer_totals.get(layer) == 1:
                    self.layer_completed_counts[layer] = 1
                    self.layer_states[layer].set("Concluída")
                elif self.running:
                    self.layer_states[layer].set("Em execução")
                break

    def _set_running(self, running: bool) -> None:
        self.running = running
        if running:
            for button in self.action_buttons:
                button.configure(state="disabled")
        else:
            self._refresh_action_states()

    def _raw_readiness(self) -> tuple[int, int]:
        manifest = self.root_path / "docs" / "fontes_dados.csv"
        if not manifest.is_file():
            return 0, 0
        try:
            with manifest.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
        except (OSError, UnicodeError, csv.Error):
            return 0, 0
        total = len(rows)
        found = sum(
            (self.root_path / row["caminho_local"]).is_file()
            for row in rows
            if row.get("caminho_local")
        )
        return found, total

    def _gold_ready(self) -> bool:
        gold = self.root_path / "data" / "gold"
        return gold.is_dir() and any(gold.rglob("*.parquet"))

    def _refresh_action_states(self) -> None:
        if not hasattr(self, "action_by_label"):
            return
        found, total = self._raw_readiness()
        raw_ready = total > 0 and found == total
        if raw_ready:
            self.readiness.set(f"Dados Raw prontos: {found}/{total} arquivos encontrados.")
        else:
            self.readiness.set(
                f"Dados Raw incompletos: {found}/{total}. "
                "Baixe os dados antes de executar o pipeline completo."
            )
        states = {
            "Baixar ou conferir dados": "normal",
            "Executar pipeline completo": "normal" if raw_ready else "disabled",
            "Baixar dados e executar tudo": "normal",
            "Validar publicação Gold": "normal" if self._gold_ready() else "disabled",
            "Abrir painel Power BI": "normal" if (self.root_path / PBIX_RELATIVE).is_file() else "disabled",
            "Abrir último relatório": "normal" if self._latest_report() else "disabled",
        }
        for label, state in states.items():
            for button in self.action_by_label.get(label, []):
                button.configure(state=state)
        if hasattr(self, "latest_report_text"):
            self.latest_report_text.set(self._latest_report_label())
        self._refresh_overview()

    def _environment(self) -> dict[str, str]:
        environment = os.environ.copy()
        environment[PROJECT_ROOT_ENV] = str(self.root_path)
        # O worker pode ser iniciado pelo executável empacotado em um Windows
        # configurado com uma página de código legada. Force UTF-8 para que a
        # saída capturada pela interface não transforme acentos em caracteres
        # inválidos.
        environment["PYTHONIOENCODING"] = "utf-8"
        environment["PYTHONUTF8"] = "1"
        environment["PIPELINE_REPORT_FORMAT"] = "txt"
        return environment

    def _worker_command(self, script: str, *arguments: str) -> list[str]:
        if getattr(sys, "frozen", False):
            return [sys.executable, WORKER_FLAG, script, *arguments]
        return [sys.executable, str(Path(__file__).resolve()), WORKER_FLAG, script, *arguments]

    def _execute(self, title: str, script: str, *arguments: str) -> None:
        command = self._worker_command(script, *arguments)
        self.events.put(("line", f"\n>>> {title}\n$ {' '.join(command)}\n"))
        process = subprocess.Popen(
            command,
            cwd=self.root_path,
            env=self._environment(),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        assert process.stdout is not None
        for line in process.stdout:
            self.current_output.append(line)
            self.events.put(("line", line))
        if process.wait() != 0:
            raise RuntimeError(f"{title} terminou com código {process.returncode}.")

    def _start(self, operation: str, commands: list[tuple[str, str, tuple[str, ...]]]) -> None:
        if self.running:
            return
        self.current_output = []
        self.last_error = ""
        self.active_layer = None
        self.execution_id = None
        self.layer_completed_counts = {layer: 0 for layer in LAYER_TOTALS}
        self.layer_totals = dict(LAYER_TOTALS)
        if any(arguments == ("validate-gold",) for _, _, arguments in commands):
            self.layer_totals["Gold"] = 1
        for state in self.layer_states.values():
            state.set("Aguardando")
        self.progress_total = 36 if any(arguments == ("full",) for _, _, arguments in commands) else 0
        if any(arguments == ("validate-gold",) for _, _, arguments in commands):
            self.progress_total = 1
        self.progress_completed = 0
        self.progress_value.set(0)
        self.progress_text.set("Aguardando etapas" if self.progress_total else "Acompanhando saída")
        self._set_running(True)
        self.status.set(f"Em execução: {operation}...")

        def target() -> None:
            try:
                for title, script, arguments in commands:
                    self.events.put(("status", title))
                    self._execute(title, script, *arguments)
                produces_report = any(script == "src/pipeline.py" for _, script, _ in commands)
                self.events.put(("success", (operation, produces_report)))
            except Exception:
                detail = traceback.format_exc()
                self.events.put(("failure", (operation, detail)))

        threading.Thread(target=target, daemon=True).start()

    def download_data(self) -> None:
        self._start("Download concluído", [
            ("Download e conferência dos insumos oficiais", "scripts/baixar_raw.py", ("--http", "--estrito")),
        ])

    def run_pipeline(self) -> None:
        found, total = self._raw_readiness()
        if total == 0 or found != total:
            messagebox.showwarning(
                APP_NAME,
                f"O pipeline ainda nao pode ser executado.\n\nDados Raw encontrados: {found}/{total}.\n"
                "Use 'Baixar dados e executar tudo' e tente novamente.",
            )
            return
        self._start("Validação concluída", [
            ("Pipeline completo e validações", "src/pipeline.py", ("full",)),
        ])

    def run_full_flow(self) -> None:
        self._start("Download e validação concluídos", [
            ("Download e conferência dos insumos oficiais", "scripts/baixar_raw.py", ("--http", "--estrito")),
            ("Pipeline completo e validações", "src/pipeline.py", ("full",)),
        ])

    def validate_gold(self) -> None:
        if not self._gold_ready():
            messagebox.showwarning(
                APP_NAME,
                "A camada Gold ainda nao foi encontrada.\n\n"
                "Execute o pipeline completo antes de validar a publicacao Gold.",
            )
            return
        self._start("Validação Gold concluída", [
            ("Validação da publicação Gold", "src/pipeline.py", ("validate-gold",)),
        ])

    def _latest_report(self) -> Path | None:
        reports = self.root_path / "data" / "relatorios"
        if not reports.is_dir():
            return None
        files = [*reports.glob("validacao_*.txt"), *reports.glob("validacao_*.md")]
        files = sorted(files, key=lambda item: item.stat().st_mtime)
        return files[-1] if files else None

    def _consume_events(self) -> None:
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "line":
                    self._update_progress_from_line(str(value))
                    self._update_layer_from_output(str(value))
                    self._append(str(value))
                elif kind == "status":
                    self.status.set(str(value))
                    self._set_active_layer_from_text(str(value))
                elif kind == "success":
                    message, produces_report = value
                    if "Download" in message:
                        message += f" em: {self.root_path / 'data/raw'}"
                    report = self._latest_report() if produces_report else None
                    if report:
                        self.report_location.set(f"Relatório salvo em: {report}")
                    elif not produces_report:
                        self.report_location.set("Download concluído; o relatório de validação será criado ao executar o pipeline.")
                    self.status.set(message)
                    self.active_layer = None
                    if self.progress_total:
                        self.progress_completed = self.progress_total
                        self.progress_value.set(100)
                        self.progress_text.set(f"{self.progress_total}/{self.progress_total} etapas")
                    self._refresh_action_states()
                    self._set_running(False)
                elif kind == "failure":
                    operation, detail = value
                    self.last_error = detail
                    self.last_error_report = self._write_error_report(str(operation), detail)
                    guidance = self._error_guidance(detail)
                    self._append(f"\n[ORIENTACAO]\n{guidance}\n")
                    self.status.set(f"Falha em: {operation}. Copie o erro ou envie o relatório.")
                    if self.active_layer:
                        self.layer_states[self.active_layer].set("Falha")
                    self.progress_text.set("Execução interrompida")
                    self.report_location.set(f"Relatório de erro salvo em: {self.last_error_report}")
                    self._append(f"\n[FALHA]\n{detail}\n")
                    self._refresh_action_states()
                    self._set_running(False)
        except Empty:
            pass
        self.after(100, self._consume_events)

    def _error_guidance(self, detail: str) -> str:
        text = detail.lower()
        if "sslerror" in text or "certificate_verify_failed" in text:
            return "A conexao segura falhou. Tente novamente pelo botao de download configurado para HTTP."
        if "rar" in text or "bsdtar" in text or "libarchive" in text:
            return "Falha ao extrair o pacote RAR. Reinstale a versao mais recente e tente o download novamente."
        if "arquivos ausentes" in text or ("raw" in text and "falha" in text):
            return "Os dados Raw estao incompletos. Use 'Baixar dados e executar tudo' antes do pipeline."
        if "permissionerror" in text or "access is denied" in text:
            return "Sem permissao para gravar na pasta do projeto. Escolha uma pasta com permissao de escrita."
        if "init.tcl" in text or "tclerror" in text:
            return "O runtime Tcl/Tk esta incompleto. Reinstale o instalador mais recente."
        return "Copie o erro completo ou abra o relatorio para diagnostico."

    def _write_error_report(self, operation: str, detail: str) -> Path:
        reports = self.root_path / "data" / "relatorios"
        reports.mkdir(parents=True, exist_ok=True)
        path = reports / f"erro_{timestamp()}.txt"
        content = "\n".join([
            f"Aplicativo: {APP_NAME} v{APP_VERSION}",
            f"Operação: {operation}",
            f"Projeto local: {self.root_path}",
            f"GitHub: {GITHUB_URL}",
            f"Gerado em UTC: {datetime.now(timezone.utc).isoformat()}",
            "",
            "SAÍDA DO PROCESSO",
            "".join(self.current_output),
            "",
            "ERRO",
            detail,
        ])
        path.write_text(content, encoding="utf-8")
        return path

    def open_pbix(self) -> None:
        pbix = self.root_path / PBIX_RELATIVE
        if not pbix.is_file():
            messagebox.showerror(APP_NAME, f"Arquivo PBIX não encontrado:\n{pbix}")
            return
        try:
            os.startfile(pbix)  # type: ignore[attr-defined]  # Windows
        except OSError as exc:
            messagebox.showerror(APP_NAME, f"Não foi possível abrir o Power BI.\n\n{exc}")

    def open_latest_report(self) -> None:
        report = self._latest_report()
        if not report:
            messagebox.showinfo(APP_NAME, "Nenhum relatório de validação foi encontrado ainda.")
            return
        os.startfile(report)  # type: ignore[attr-defined]  # Windows

    def copy_error(self) -> None:
        if not self.last_error:
            messagebox.showinfo(APP_NAME, "Nenhum erro foi registrado nesta sessão.")
            return
        self._copy(
            "SAÍDA DO PROCESSO\n"
            + "".join(self.current_output)
            + "\nERRO\n"
            + self.last_error
        )

    def open_error_report(self) -> None:
        if not self.last_error_report or not self.last_error_report.is_file():
            messagebox.showinfo(APP_NAME, "Nenhum relatório de erro foi registrado nesta sessão.")
            return
        os.startfile(self.last_error_report)  # type: ignore[attr-defined]  # Windows

    def email_support(self) -> None:
        report = self.last_error_report or self._latest_report()
        body = (
            "Olá, Milton.\n\n"
            "Encontrei um problema no Pipeline de Dados Educacionais. "
            "Anexo o relatório indicado abaixo.\n\n"
            f"Projeto: {GITHUB_URL}\n"
            f"Pasta local: {self.root_path}\n"
            f"Relatório: {report if report else 'não disponível'}\n"
        )
        link = f"mailto:{SUPPORT_EMAIL}?{urlencode({'subject': 'Erro no Pipeline de Dados Educacionais', 'body': body})}"
        webbrowser.open(link)

    def _create_pbix_shortcut_if_possible(self) -> None:
        if os.name != "nt":
            return
        pbix = self.root_path / PBIX_RELATIVE
        if not pbix.is_file():
            return
        desktop = Path(os.environ.get("USERPROFILE", "")) / "Desktop"
        shortcut = desktop / "Painel de Indicadores Educacionais.lnk"
        if shortcut.exists():
            return
        escaped_target = str(pbix).replace("'", "''")
        escaped_shortcut = str(shortcut).replace("'", "''")
        command = (
            "$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut('"
            + escaped_shortcut
            + "'); $shortcut.TargetPath = '"
            + escaped_target
            + "'; $shortcut.WorkingDirectory = '"
            + str(pbix.parent).replace("'", "''")
            + "'; $shortcut.Save()"
        )
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )


def main() -> None:
    if worker_requested():
        return
    if tk is None or ttk is None or messagebox is None:
        raise RuntimeError(
            "Tkinter não está disponível. Use o executável Windows empacotado "
            "ou instale o componente Tk do Python."
        )
    os.environ.setdefault(PROJECT_ROOT_ENV, str(project_root()))
    app = PipelineApp()
    app.mainloop()


if __name__ == "__main__":
    main()
