import os
from pathlib import Path


# Diretório raiz do projeto
BASE_DIR = Path(__file__).resolve().parent.parent


def resolver_caminho(valor, padrao):
    """
    Resolve caminhos absolutos ou relativos.
    Caminhos relativos são considerados a partir da raiz do projeto.
    """
    caminho = Path(valor) if valor else padrao

    if not caminho.is_absolute():
        caminho = BASE_DIR / caminho

    return caminho.resolve()


# Diretórios operacionais
DATA_DIR = resolver_caminho(
    os.getenv("DATASOLUTIONS_DATA_DIR"),
    Path("data")
)

OUTPUTS_DIR = resolver_caminho(
    os.getenv("DATASOLUTIONS_OUTPUTS_DIR"),
    Path("outputs")
)


# Arquivos de entrada e processamento
ARQUIVO_DADOS = resolver_caminho(
    os.getenv("DATASOLUTIONS_INPUT_FILE"),
    DATA_DIR / "vendas_brutas.csv"
)

ARQUIVO_TRATADO = resolver_caminho(
    os.getenv("DATASOLUTIONS_TREATED_FILE"),
    DATA_DIR / "vendas_tratadas.csv"
)

ARQUIVO_PENDENTE = resolver_caminho(
    os.getenv("DATASOLUTIONS_PENDING_FILE"),
    OUTPUTS_DIR / "registros_pendentes.csv"
)


# Relatórios
ARQUIVO_RELATORIO_VALIDACAO = resolver_caminho(
    os.getenv("DATASOLUTIONS_VALIDATION_REPORT"),
    OUTPUTS_DIR / "relatorio_validacao.txt"
)

ARQUIVO_RELATORIO_AUDITORIA = resolver_caminho(
    os.getenv("DATASOLUTIONS_AUDIT_REPORT"),
    OUTPUTS_DIR / "relatorio_auditoria.txt"
)

ARQUIVO_RELATORIO_TRATADO = resolver_caminho(
    os.getenv("DATASOLUTIONS_TREATED_REPORT"),
    OUTPUTS_DIR / "relatorio_base_tratada.txt"
)


# Histórico de execuções
ARQUIVO_HISTORICO = resolver_caminho(
    os.getenv("DATASOLUTIONS_HISTORY_FILE"),
    OUTPUTS_DIR / "historico_execucoes.csv"
)


# Logging operacional
ARQUIVO_LOG = resolver_caminho(
    os.getenv("DATASOLUTIONS_LOG_FILE"),
    OUTPUTS_DIR / "pipeline.log"
)

NIVEL_LOG = os.getenv("DATASOLUTIONS_LOG_LEVEL", "INFO").upper()

NIVEIS_LOG_VALIDOS = {
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
}

if NIVEL_LOG not in NIVEIS_LOG_VALIDOS:
    raise ValueError(
        f"Nível de logging inválido: {NIVEL_LOG}. "
        f"Valores permitidos: {', '.join(sorted(NIVEIS_LOG_VALIDOS))}"
    )
