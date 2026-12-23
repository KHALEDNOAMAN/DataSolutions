import logging

from configuracoes import ARQUIVO_LOG, NIVEL_LOG, OUTPUTS_DIR


def configurar_logging():
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("datasolutions.pipeline")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    if logger.handlers:
        return logger

    formato = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    arquivo = logging.FileHandler(ARQUIVO_LOG, encoding="utf-8")
    arquivo.setLevel(logging.DEBUG)
    arquivo.setFormatter(formato)

    terminal = logging.StreamHandler()
    terminal.setLevel(getattr(logging, NIVEL_LOG))
    terminal.setFormatter(formato)

    logger.addHandler(arquivo)
    logger.addHandler(terminal)

    return logger
