import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PASTA_OUTPUTS = BASE_DIR / "outputs"
ARQUIVO_LOG = PASTA_OUTPUTS / "pipeline.log"


def configurar_logging():
    """
    Configura o registro operacional do pipeline.
    Os logs são gravados em arquivo e exibidos no terminal.
    """
    PASTA_OUTPUTS.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("datasolutions.pipeline")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    if logger.handlers:
        return logger

    formato = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    arquivo = logging.FileHandler(
        ARQUIVO_LOG,
        encoding="utf-8"
    )
    arquivo.setLevel(logging.DEBUG)
    arquivo.setFormatter(formato)

    terminal = logging.StreamHandler()
    terminal.setLevel(logging.INFO)
    terminal.setFormatter(formato)

    logger.addHandler(arquivo)
    logger.addHandler(terminal)

    return logger
