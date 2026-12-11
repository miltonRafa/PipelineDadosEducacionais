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
from urllib.parse import urlencode

try:
    import tkinter as tk
    from tkinter import messagebox, ttk
except ModuleNotFoundError:  # Permite executar o worker em ambientes mínimos.
    tk = None
    messagebox = None
    ttk = None


APP_NAME = "Pipeline de Dados Educacionais"
APP_VERSION = "1.2.3"
GITHUB_URL = "https://github.com/miltonRafa/PipelineDadosEducacionais"
SUPPORT_EMAIL = "miltonrs.dev@gmail.com"
WORKER_FLAG = "--pipeline-worker"
PROJECT_ROOT_ENV = "PIPELINE_EDUCACIONAL_ROOT"
PBIX_RELATIVE = Path("powerbi/pbix/analise_indicadores_PND_oficial.pbix")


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
        self.status = tk.StringVar(value="Pronto para iniciar.")
        self.location = tk.StringVar(value=f"Projeto local: {self.root_path}")
        self.report_location = tk.StringVar(value="Nenhum relatório gerado nesta sessão.")

        self.readiness = tk.StringVar(value="Verificando dados disponiveis...")
        self.title(APP_NAME)
        self.geometry("980x700")
        self.minsize(820, 580)
        self._build_interface()
        self._create_pbix_shortcut_if_possible()
        self.after(100, self._consume_events)

    def _build_interface(self) -> None:
        container = ttk.Frame(self, padding=16)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text=APP_NAME, font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(
            container,
            text="Execução local do pipeline, download de fontes oficiais e validações rastreáveis.",
        ).pack(anchor="w", pady=(2, 12))

        info = ttk.LabelFrame(container, text="Projeto", padding=10)
        info.pack(fill="x")
        ttk.Label(info, text=self.location.get(), wraplength=880).pack(anchor="w")
        ttk.Label(info, text=f"Versão do aplicativo: v{APP_VERSION}").pack(anchor="w")
        ttk.Label(info, text=f"GitHub: {GITHUB_URL}", foreground="#0563C1").pack(anchor="w")
        ttk.Label(info, textvariable=self.readiness, wraplength=880).pack(anchor="w", pady=(4, 0))
        links = ttk.Frame(info)
        links.pack(anchor="w", pady=(6, 0))
        ttk.Button(links, text="Abrir repositório", command=lambda: webbrowser.open(GITHUB_URL)).pack(side="left")
        ttk.Button(links, text="Copiar endereço", command=lambda: self._copy(GITHUB_URL)).pack(side="left", padx=6)

        actions = ttk.LabelFrame(container, text="Ações", padding=10)
        actions.pack(fill="x", pady=10)
        self.action_buttons: list[ttk.Button] = []
        self.action_by_label: dict[str, ttk.Button] = {}
        self._action(actions, "Baixar ou conferir dados", self.download_data)
        self._action(actions, "Executar pipeline completo", self.run_pipeline)
        self._action(actions, "Baixar dados e executar tudo", self.run_full_flow)
        self._action(actions, "Validar publicação Gold", self.validate_gold)
        self._action(actions, "Abrir painel Power BI", self.open_pbix)
        self._action(actions, "Abrir último relatório", self.open_latest_report)

        result = ttk.LabelFrame(container, text="Resultado da execução", padding=10)
        result.pack(fill="x")
        ttk.Label(result, textvariable=self.status, font=("Segoe UI", 10, "bold"), wraplength=880).pack(anchor="w")
        ttk.Label(result, textvariable=self.report_location, wraplength=880).pack(anchor="w", pady=(4, 0))

        output = ttk.LabelFrame(container, text="Acompanhamento e erros copiáveis", padding=8)
        output.pack(fill="both", expand=True, pady=(10, 0))
        self.console = tk.Text(output, height=18, wrap="word", state="disabled", font=("Consolas", 9))
        scrollbar = ttk.Scrollbar(output, orient="vertical", command=self.console.yview)
        self.console.configure(yscrollcommand=scrollbar.set)
        self.console.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        error_actions = ttk.Frame(container)
        error_actions.pack(anchor="e", pady=(8, 0))
        ttk.Button(error_actions, text="Copiar erro", command=self.copy_error).pack(side="left")
        ttk.Button(error_actions, text="Abrir relatório de erro", command=self.open_error_report).pack(side="left", padx=6)
        ttk.Button(error_actions, text="Enviar erro por e-mail", command=self.email_support).pack(side="left")
        self._refresh_action_states()

    def _action(self, parent: ttk.Frame, label: str, command) -> None:
        button = ttk.Button(parent, text=label, command=command)
        button.pack(side="left", padx=(0, 7), pady=2)
        self.action_buttons.append(button)
        self.action_by_label[label] = button

    def _copy(self, value: str) -> None:
        self.clipboard_clear()
        self.clipboard_append(value)
        self.status.set("Conteúdo copiado para a área de transferência.")

    def _append(self, text: str) -> None:
        self.console.configure(state="normal")
        self.console.insert("end", text)
        self.console.see("end")
        self.console.configure(state="disabled")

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
            button = self.action_by_label.get(label)
            if button is not None:
                button.configure(state=state)

    def _environment(self) -> dict[str, str]:
        environment = os.environ.copy()
        environment[PROJECT_ROOT_ENV] = str(self.root_path)
        # O worker pode ser iniciado pelo executável empacotado em um Windows
        # configurado com uma página de código legada. Force UTF-8 para que a
        # saída capturada pela interface não transforme acentos em caracteres
        # inválidos.
        environment["PYTHONIOENCODING"] = "utf-8"
        environment["PYTHONUTF8"] = "1"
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
        files = sorted(reports.glob("validacao_*.md"), key=lambda item: item.stat().st_mtime)
        return files[-1] if files else None

    def _consume_events(self) -> None:
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "line":
                    self._append(str(value))
                elif kind == "status":
                    self.status.set(str(value))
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
                    self._refresh_action_states()
                    self._set_running(False)
                elif kind == "failure":
                    operation, detail = value
                    self.last_error = detail
                    self.last_error_report = self._write_error_report(str(operation), detail)
                    guidance = self._error_guidance(detail)
                    self._append(f"\n[ORIENTACAO]\n{guidance}\n")
                    self.status.set(f"Falha em: {operation}. Copie o erro ou envie o relatório.")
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
