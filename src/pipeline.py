from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[1]


def data_root() -> Path:
    """Retorna a raiz dos dados, permitindo substituição de ROOT nos testes."""
    return Path(os.environ.get("PIPELINE_EDUCACIONAL_DATA_ROOT", str(ROOT))).resolve()


DATA_ROOT = data_root()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src import publicacao


@dataclass(frozen=True)
class Step:
    name: str
    script: str


@dataclass(frozen=True)
class CompletedStep:
    step: Step
    duration_seconds: float


RAW_PREFLIGHT = Step("Raw - verificacao de integridade", "scripts/gerar_manifesto_raw.py")

BRONZE_STEPS = [
    Step("Bronze Rendimento - ingestao", "src/bronze/rendimento/ingest_rendimento.py"),
    Step("Bronze Rendimento - validacao", "src/bronze/rendimento/validar_bronze_rendimento.py"),
    Step("Bronze TDI - ingestao", "src/bronze/tdi/ingest_tdi.py"),
    Step("Bronze TDI - validacao", "src/bronze/tdi/validar_bronze_tdi.py"),
    Step("Bronze IDEB - ingestao", "src/bronze/ideb/ingest_ideb.py"),
    Step("Bronze IDEB - validacao", "src/bronze/ideb/validar_bronze_ideb.py"),
    Step("Bronze SAEB - ingestao historica", "src/bronze/saeb/ingest_saeb.py"),
    Step("Bronze SAEB - validacao historica", "src/bronze/saeb/validar_bronze_saeb.py"),
    Step("Bronze SAEB 2023 UF - ingestao", "src/bronze/saeb/ingest_saeb_resultados_2023.py"),
    Step("Bronze SAEB 2023 UF - validacao", "src/bronze/saeb/validar_bronze_saeb_resultados_2023.py"),
    Step("Bronze PND - ingestao", "src/bronze/pnd/ingest_pnd.py"),
    Step("Bronze PND - validacao", "src/bronze/pnd/validar_bronze_pnd.py"),
]

SILVER_STEPS = [
    Step("Silver Rendimento - transformacao", "src/silver/rendimento/transformar_rendimento.py"),
    Step("Silver Rendimento - validacao", "src/silver/rendimento/validar_silver_rendimento.py"),
    Step("Silver TDI - transformacao", "src/silver/tdi/transformar_tdi.py"),
    Step("Silver TDI - validacao", "src/silver/tdi/validar_silver_tdi.py"),
    Step("Silver IDEB - transformacao", "src/silver/ideb/transformar_ideb.py"),
    Step("Silver IDEB - validacao", "src/silver/ideb/validar_silver_ideb.py"),
    Step("Silver SAEB - transformacao", "src/silver/saeb/transformar_saeb.py"),
    Step("Silver SAEB - validacao", "src/silver/saeb/validar_silver_saeb.py"),
    Step("Silver PND - transformacao", "src/silver/pnd/transformar_pnd.py"),
    Step("Silver PND - validacao", "src/silver/pnd/validar_silver_pnd.py"),
]

GOLD_BUILD_STEPS = [
    Step("Gold Dimensoes - transformacao", "src/gold/dimensoes/transformar_dimensoes.py"),
    Step("Gold Dimensoes - validacao", "src/gold/dimensoes/validar_dimensoes.py"),
    Step("Gold Rendimento - fato", "src/gold/rendimento/transformar_rendimento.py"),
    Step("Gold Rendimento - validacao", "src/gold/rendimento/validar_fato_rendimento.py"),
    Step("Gold TDI - fato", "src/gold/tdi/transformar_tdi.py"),
    Step("Gold TDI - validacao", "src/gold/tdi/validar_fato_tdi.py"),
    Step("Gold IDEB - fato", "src/gold/ideb/transformar_ideb.py"),
    Step("Gold IDEB - validacao", "src/gold/ideb/validar_fato_ideb.py"),
    Step("Gold SAEB - fato", "src/gold/saeb/transformar_saeb.py"),
    Step("Gold SAEB - validacao", "src/gold/saeb/validar_fato_saeb.py"),
    Step("Gold PND - fato", "src/gold/pnd/transformar_pnd.py"),
    Step("Gold PND - validacao", "src/gold/pnd/validar_fato_pnd.py"),
]

VALIDATE_GOLD_STEPS = [
    Step("Gold - validacao global", "src/gold/validar_gold.py"),
]

COMMANDS = {
    "bronze": BRONZE_STEPS,
    "silver": SILVER_STEPS,
    "gold": GOLD_BUILD_STEPS + VALIDATE_GOLD_STEPS,
    "validate-gold": VALIDATE_GOLD_STEPS,
    "full": BRONZE_STEPS + SILVER_STEPS + GOLD_BUILD_STEPS + VALIDATE_GOLD_STEPS,
}

VALIDATION_CATALOG = {
    "scripts/gerar_manifesto_raw.py": (
        "Os 54 insumos oficiais esperados na camada Raw.",
        "Confere caminhos únicos, presença dos arquivos e hashes SHA-256 contra o manifesto aprovado.",
    ),
    "src/bronze/rendimento/validar_bronze_rendimento.py": (
        "A cópia técnica do Rendimento Escolar na Bronze.",
        "Compara estrutura, valores e metadados de origem com os arquivos Raw.",
    ),
    "src/bronze/tdi/validar_bronze_tdi.py": (
        "A cópia técnica da TDI na Bronze.",
        "Compara estrutura, valores e metadados de origem com os arquivos Raw.",
    ),
    "src/bronze/ideb/validar_bronze_ideb.py": (
        "A cópia técnica do IDEB na Bronze.",
        "Confere abas, cabeçalhos, valores, linhas de origem e hash do arquivo Raw.",
    ),
    "src/bronze/saeb/validar_bronze_saeb.py": (
        "Os microdados históricos do SAEB na Bronze.",
        "Confere inventário, esquema, valores, metadados de origem e hashes dos arquivos Raw.",
    ),
    "src/bronze/saeb/validar_bronze_saeb_resultados_2023.py": (
        "O agregado oficial do SAEB 2023 por UF na Bronze.",
        "Confere o layout oficial, os estratos públicos, os valores e a rastreabilidade até a fonte Raw.",
    ),
    "src/bronze/pnd/validar_bronze_pnd.py": (
        "Os microdados da PND 2025 na Bronze.",
        "Confere estrutura, linhas, campos técnicos e rastreabilidade em relação ao arquivo Raw.",
    ),
    "src/silver/rendimento/validar_silver_rendimento.py": (
        "O recorte público e harmonizado de Rendimento Escolar na Silver.",
        "Valida domínio, grão, completude, valores e rastreabilidade em relação à Bronze.",
    ),
    "src/silver/tdi/validar_silver_tdi.py": (
        "O recorte público e harmonizado de TDI na Silver.",
        "Valida domínio, grão, completude, valores e rastreabilidade em relação à Bronze.",
    ),
    "src/silver/ideb/validar_silver_ideb.py": (
        "O recorte público e harmonizado de IDEB na Silver.",
        "Valida domínio, grão, completude, valores e rastreabilidade em relação à Bronze.",
    ),
    "src/silver/saeb/validar_silver_saeb.py": (
        "Os resultados oficiais do SAEB selecionados na Silver.",
        "Compara os registros com a Bronze e valida domínio, grão, recorte e rastreabilidade.",
    ),
    "src/silver/pnd/validar_silver_pnd.py": (
        "A população analítica da PND 2025 na Silver.",
        "Valida elegibilidade, notas, classificação, áreas, completude e rastreabilidade em relação à Bronze.",
    ),
    "src/gold/dimensoes/validar_dimensoes.py": (
        "As dimensões analíticas de UF, tempo, etapa, área e município.",
        "Confere esquema, domínio de códigos, cardinalidade e unicidade das chaves.",
    ),
    "src/gold/rendimento/validar_fato_rendimento.py": (
        "A fato analítica de Rendimento Escolar na Gold.",
        "Compara valores com a Silver e confere estrutura, grão e integridade com as dimensões.",
    ),
    "src/gold/tdi/validar_fato_tdi.py": (
        "A fato analítica de TDI na Gold.",
        "Compara valores com a Silver e confere estrutura, grão e integridade com as dimensões.",
    ),
    "src/gold/ideb/validar_fato_ideb.py": (
        "A fato analítica de IDEB na Gold.",
        "Compara valores com a Silver e confere estrutura, grão e integridade com as dimensões.",
    ),
    "src/gold/saeb/validar_fato_saeb.py": (
        "A fato analítica de SAEB na Gold.",
        "Compara proficiências oficiais com a Silver e confere estrutura, grão e integridade dimensional.",
    ),
    "src/gold/pnd/validar_fato_pnd.py": (
        "A fato analítica da PND 2025 na Gold.",
        "Compara resultados com a Silver e confere notas, classificação, grão e integridade dimensional.",
    ),
    "src/gold/validar_gold.py": (
        "O conjunto publicado da Gold, consumido pelo Power BI.",
        "Confere todas as dimensões e fatos: esquema, contagens, domínios, chaves e integridade referencial.",
    ),
}


def run_step(step: Step, dry_run: bool, *args: str, workdir=None) -> float:
    """Executa uma etapa e devolve sua duração somente se ela for aprovada."""
    script = ROOT / step.script

    if not script.is_file():
        raise FileNotFoundError(f"Script nao encontrado: {step.script}")

    command = [sys.executable, str(script), *args]
    print("=" * 100)
    print(step.name)
    print(" ".join(command))
    print("=" * 100)

    if dry_run:
        return 0.0

    environment = os.environ.copy()
    environment.setdefault("PYTHONIOENCODING", "utf-8")
    started = perf_counter()
    subprocess.run(command, cwd=workdir or ROOT, check=True, env=environment)
    duration = perf_counter() - started
    print(f"[OK] {step.name} ({duration:.1f}s)")
    return duration


def is_data_validation(step: Step) -> bool:
    return step == RAW_PREFLIGHT or "validar_" in step.script


def validation_details(step: Step) -> tuple[str, str]:
    try:
        return VALIDATION_CATALOG[step.script]
    except KeyError as exc:
        raise RuntimeError(f"Controle sem descrição pública: {step.script}") from exc


def expected_validation_count(command: str) -> int:
    if command == "validate-gold":
        return 1

    steps = COMMANDS[command]
    if command == "gold":
        steps = [
            *[step for step in BRONZE_STEPS + SILVER_STEPS if "validar_" in step.script],
            *steps,
        ]
    return 1 + sum(is_data_validation(step) for step in steps)


def write_validation_report(command: str, completed: list[CompletedStep]) -> Path:
    """Registra as evidências da execução em Markdown ou texto simples.

    A interface Windows solicita texto simples por meio de
    ``PIPELINE_REPORT_FORMAT=txt``. O padrão Markdown é mantido para a CLI e
    para preservar a compatibilidade com as evidências históricas.
    """
    validations = [result for result in completed if is_data_validation(result.step)]
    duration = sum(result.duration_seconds for result in completed)
    generated_at = datetime.now(timezone.utc)
    reports = data_root() / "data" / "relatorios"
    reports.mkdir(parents=True, exist_ok=True)
    extension = ".txt" if os.environ.get("PIPELINE_REPORT_FORMAT", "").lower() == "txt" else ".md"
    report = reports / f"validacao_{command}_{generated_at.strftime('%Y%m%dT%H%M%S%fZ')}{extension}"

    if extension == ".txt":
        separator = "=" * 88
        lines = [
            "RELATÓRIO DE VALIDAÇÃO DO PIPELINE",
            separator,
            "CABEÇALHO",
            f"Resultado: APROVADO",
            f"Comando executado: {command}",
            f"Gerado em (UTC): {generated_at.isoformat()}",
            f"Etapas aprovadas: {len(completed)}",
            f"Controles de dados aprovados: {len(validations)} de {expected_validation_count(command)}",
            f"Duração das etapas: {duration:.1f} s",
            "",
            "ETAPAS EXECUTADAS",
            separator,
        ]
        for result in completed:
            lines.extend([
                "Resultado: APROVADO",
                f"Etapa: {result.step.name}",
                f"Script: {result.step.script}",
                f"Duração: {result.duration_seconds:.1f} s",
                "-" * 88,
            ])
        lines.extend([
            "CONTROLES DE DADOS EXECUTADOS",
            separator,
            "Cada controle foi aprovado porque o script de validação terminou sem divergências ou exceções.",
            "",
        ])
        for result in validations:
            what, how = validation_details(result.step)
            lines.extend([
                "Resultado: APROVADO",
                f"Controle: {result.step.name}",
                f"Script: {result.step.script}",
                f"O que foi validado: {what}",
                f"Como foi validado: {how}",
                f"Duração: {result.duration_seconds:.1f} s",
                "-" * 88,
            ])
    else:
        lines = [
            "# Relatório de validação do pipeline",
            "",
            "- **Resultado:** APROVADO",
            f"- **Comando executado:** `{command}`",
            f"- **Gerado em (UTC):** {generated_at.isoformat()}",
            f"- **Etapas aprovadas:** {len(completed)}",
            (
                "- **Controles de dados aprovados:** "
                f"{len(validations)} de {expected_validation_count(command)}"
            ),
            f"- **Duração das etapas:** {duration:.1f} s",
            "",
            "## Etapas executadas",
            "",
            "| Resultado | Etapa | Script | Duração |",
            "|---|---|---|---:|",
            *[
                (
                    f"| APROVADO | {result.step.name} | `{result.step.script}` | "
                    f"{result.duration_seconds:.1f} s |"
                )
                for result in completed
            ],
            "",
            "## Controles de dados executados",
            "",
            (
                "Cada item abaixo foi aprovado porque o script de validação foi concluído "
                "sem divergências ou exceções."
            ),
            "",
        ]
        for result in validations:
            what, how = validation_details(result.step)
            lines.extend([
                f"### APROVADO — {result.step.name}",
                "",
                f"- **Script:** `{result.step.script}`",
                f"- **O que foi validado:** {what}",
                f"- **Como foi validado:** {how}",
                f"- **Duração:** {result.duration_seconds:.1f} s",
                "",
            ])

    latest = data_root() / "data" / "execucoes" / "ultima.json"
    if latest.is_file():
        record = json.loads(latest.read_text(encoding="utf-8"))
        if extension == ".txt":
            lines.extend([
                "RASTREABILIDADE DA EXECUÇÃO",
                separator,
                f"Identificador registrado: {record.get('id', 'nao informado')}",
                f"Registro operacional: {latest}",
                "",
            ])
        else:
            lines.extend([
                "## Rastreabilidade da execução",
                "",
                f"- **Identificador registrado:** `{record.get('id', 'nao informado')}`",
                f"- **Registro operacional:** `{latest}`",
                "",
            ])

    limit = (
        "Este relatório registra a validação de dados executada pelo comando. "
        "Os testes automatizados de software não são executados por este comando; "
        "eles devem ser rodados separadamente com "
        "python -m unittest discover -s tests -v."
    )
    if extension == ".txt":
        lines.extend(["LIMITE DESTE RELATÓRIO", separator, limit, ""])
    else:
        lines.extend(["## Limite deste relatório", "", limit.replace("python -m unittest discover -s tests -v.", "`python -m unittest discover -s tests -v`."), ""])
    report.write_text("\n".join(lines), encoding="utf-8")
    return report.resolve()


def print_execution_evidence(
    command: str,
    completed: list[CompletedStep],
    report: Path | None = None,
) -> None:
    """Resume no terminal os controles que aprovaram a execução atual."""
    validations = [result for result in completed if is_data_validation(result.step)]
    duration = sum(result.duration_seconds for result in completed)

    print("=" * 100)
    print("EVIDENCIAS DE VALIDACAO DA EXECUCAO")
    print(f"Comando: {command}")
    print(f"Etapas aprovadas: {len(completed)}")
    print(
        "Controles de dados aprovados: "
        f"{len(validations)} de {expected_validation_count(command)}"
    )
    print(f"Duracao das etapas: {duration:.1f}s")
    for result in validations:
        what, how = validation_details(result.step)
        print(f"[APROVADO] {result.step.name} ({result.duration_seconds:.1f}s)")
        print(f"  O que foi validado: {what}")
        print(f"  Como foi validado: {how}")

    latest = data_root() / "data" / "execucoes" / "ultima.json"
    if latest.is_file():
        record = json.loads(latest.read_text(encoding="utf-8"))
        print(f"Identificador de execucao registrado: {record.get('id', 'nao informado')}")
        print(f"Registro rastreavel: {latest}")

    print("Aprovado significa que o controle foi concluido sem divergencias ou excecoes.")
    print("Testes automatizados de software nao sao executados por este comando.")
    print("Execute 'python -m unittest discover -s tests -v' para verifica-los separadamente.")
    if report is not None:
        print(f"Relatorio salvo em: {report.as_posix()}")
    print("=" * 100)


def list_commands() -> None:
    print("Comandos disponiveis:")
    for command, steps in COMMANDS.items():
        print(f"- {command}: {len(steps)} etapa(s)")

    print()
    print("Use --dry-run para listar a sequencia sem executar.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Orquestra scripts do pipeline educacional.",
    )
    parser.add_argument(
        "command",
        nargs="?",
        choices=sorted(COMMANDS),
        help="Etapa a executar.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="Lista comandos disponiveis.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra a sequencia de scripts sem executar.",
    )

    parser.add_argument("--last-valid", action="store_true",
                        help="Verifica explicitamente a ultima publicacao valida anterior.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.list:
        list_commands()
        return

    if not args.command:
        list_commands()
        return

    required = [step.script for step in BRONZE_STEPS + SILVER_STEPS + GOLD_BUILD_STEPS
                + VALIDATE_GOLD_STEPS if "validar_" in step.script]
    if args.command == "validate-gold" and not args.dry_run:
        completed: list[CompletedStep] = []
        with publicacao.execution_lock(ROOT):
            publicacao.recover(ROOT)
            publication = publicacao.verify(ROOT, required, args.last_valid)
            validation_args = ["--structure-only"]
            if args.last_valid:
                from src.referencias_pnd import DICIONARIO_RELATIVE

                dictionary = publicacao.archived_pnd_dictionary(
                    ROOT, publication, DICIONARIO_RELATIVE
                )
                validation_args.extend(["--pnd-dictionary", str(dictionary)])
            duration = run_step(VALIDATE_GOLD_STEPS[0], False, *validation_args)
            if not isinstance(duration, (int, float)):
                duration = 0.0
            completed.append(CompletedStep(VALIDATE_GOLD_STEPS[0], duration))
        report = write_validation_report(args.command, completed)
        print_execution_evidence(args.command, completed, report)
        return
    if args.dry_run:
        if args.command == "full":
            run_step(RAW_PREFLIGHT, True, "--check")
        for step in COMMANDS[args.command]:
            run_step(step, True)
        return

    steps = COMMANDS[args.command]
    if args.command == "gold":
        steps = [s for s in BRONZE_STEPS + SILVER_STEPS if "validar_" in s.script] + steps
    completed: list[CompletedStep] = []

    def run_isolated(step, work):
        if step is None:
            duration = run_step(RAW_PREFLIGHT, False, "--check", workdir=data_root())
            completed.append(CompletedStep(RAW_PREFLIGHT, duration))
        elif step in VALIDATE_GOLD_STEPS:
            duration = run_step(step, False, "--structure-only", workdir=work)
            completed.append(CompletedStep(step, duration))
        else:
            duration = run_step(step, False, workdir=work)
            completed.append(CompletedStep(step, duration))

    publicacao.execute(ROOT, args.command, steps, required, run_isolated)

    print("=" * 100)
    print(f"Pipeline concluido: {args.command}")
    print("=" * 100)
    report = write_validation_report(args.command, completed)
    print_execution_evidence(args.command, completed, report)


if __name__ == "__main__":
    main()
