import os
import subprocess
import sys
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parents[1] / "src"


def executar_configuracao(variaveis=None):
    """Executa o módulo de configurações em um processo isolado."""

    ambiente = os.environ.copy()

    variaveis_configuracao = [
        chave for chave in ambiente
        if chave.startswith("DATASOLUTIONS_")
    ]

    for chave in variaveis_configuracao:
        ambiente.pop(chave)

    if variaveis:
        ambiente.update(variaveis)

    codigo = """
import configuracoes as c

for nome in (
    "DATA_DIR",
    "OUTPUTS_DIR",
    "ARQUIVO_DADOS",
    "ARQUIVO_TRATADO",
    "ARQUIVO_PENDENTE",
    "ARQUIVO_RELATORIO_VALIDACAO",
    "ARQUIVO_RELATORIO_AUDITORIA",
    "ARQUIVO_RELATORIO_TRATADO",
    "ARQUIVO_HISTORICO",
    "ARQUIVO_LOG",
    "NIVEL_LOG",
):
    print(f"{nome}={getattr(c, nome)}")
"""

    return subprocess.run(
        [sys.executable, "-c", codigo],
        cwd=SRC_DIR,
        env=ambiente,
        capture_output=True,
        text=True,
    )


def test_configuracoes_padrao():
    """Deve utilizar os caminhos padrão quando não há parâmetros."""

    resultado = executar_configuracao()

    assert resultado.returncode == 0

    configuracoes = dict(
        linha.split("=", 1)
        for linha in resultado.stdout.splitlines()
    )

    raiz = SRC_DIR.parent

    assert configuracoes["DATA_DIR"] == str(raiz / "data")
    assert configuracoes["OUTPUTS_DIR"] == str(raiz / "outputs")
    assert configuracoes["ARQUIVO_DADOS"] == str(
        raiz / "data" / "vendas_brutas.csv"
    )
    assert configuracoes["ARQUIVO_LOG"] == str(
        raiz / "outputs" / "pipeline.log"
    )
    assert configuracoes["NIVEL_LOG"] == "INFO"


def test_diretorios_personalizados(tmp_path):
    """Deve aceitar diretórios de entrada e saída personalizados."""

    dados = tmp_path / "dados"
    saidas = tmp_path / "resultados"

    resultado = executar_configuracao({
        "DATASOLUTIONS_DATA_DIR": str(dados),
        "DATASOLUTIONS_OUTPUTS_DIR": str(saidas),
    })

    assert resultado.returncode == 0

    configuracoes = dict(
        linha.split("=", 1)
        for linha in resultado.stdout.splitlines()
    )

    assert configuracoes["DATA_DIR"] == str(dados)
    assert configuracoes["OUTPUTS_DIR"] == str(saidas)
    assert configuracoes["ARQUIVO_DADOS"] == str(
        dados / "vendas_brutas.csv"
    )
    assert configuracoes["ARQUIVO_LOG"] == str(
        saidas / "pipeline.log"
    )
    assert configuracoes["ARQUIVO_HISTORICO"] == str(
        saidas / "historico_execucoes.csv"
    )


def test_arquivos_personalizados(tmp_path):
    """Deve aceitar caminhos individuais para os arquivos."""

    arquivo_entrada = tmp_path / "entrada.csv"
    arquivo_log = tmp_path / "logs" / "execucao.log"

    resultado = executar_configuracao({
        "DATASOLUTIONS_INPUT_FILE": str(arquivo_entrada),
        "DATASOLUTIONS_LOG_FILE": str(arquivo_log),
    })

    assert resultado.returncode == 0

    configuracoes = dict(
        linha.split("=", 1)
        for linha in resultado.stdout.splitlines()
    )

    assert configuracoes["ARQUIVO_DADOS"] == str(arquivo_entrada)
    assert configuracoes["ARQUIVO_LOG"] == str(arquivo_log)


def test_caminho_relativo_personalizado():
    """Deve resolver caminhos relativos a partir da raiz do projeto."""

    resultado = executar_configuracao({
        "DATASOLUTIONS_INPUT_FILE": "dados/entrada.csv",
    })

    assert resultado.returncode == 0

    configuracoes = dict(
        linha.split("=", 1)
        for linha in resultado.stdout.splitlines()
    )

    assert configuracoes["ARQUIVO_DADOS"] == str(
        SRC_DIR.parent / "dados" / "entrada.csv"
    )


def test_nivel_logging_invalido():
    """Deve rejeitar níveis de logging não permitidos."""

    resultado = executar_configuracao({
        "DATASOLUTIONS_LOG_LEVEL": "INVALIDO",
    })

    assert resultado.returncode != 0
    assert "Nível de logging inválido: INVALIDO" in resultado.stderr
