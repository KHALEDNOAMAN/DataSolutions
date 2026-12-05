
import logging
from pathlib import Path
from time import perf_counter

from importar_dados import importar_dados
from validar_dados import validar_dados
from auditoria_dados import auditar_dados, gerar_relatorio_auditoria
from gerar_relatorio import gerar_relatorio as gerar_relatorio_original

from tratar_dados import tratar_dados

from validar_base_tratada import (
    importar_base_tratada,
    validar_base,
    verificar_aprovacao,
    gerar_relatorio as gerar_relatorio_tratado
)

from registrar_log import registrar_log
from configurar_logging import configurar_logging


# Caminhos do projeto
BASE_DIR = Path(__file__).resolve().parent.parent

ARQUIVO_RELATORIO_ORIGINAL = (
    BASE_DIR / "outputs" / "relatorio_validacao.txt"
)

ARQUIVO_RELATORIO_AUDITORIA = (
    BASE_DIR / "outputs" / "relatorio_auditoria.txt"
)

ARQUIVO_RELATORIO_TRATADO = (
    BASE_DIR / "outputs" / "relatorio_base_tratada.txt"
)


def executar_etapa(logger, nome, funcao, *args):
    """Executa uma etapa registrando início, duração e falhas."""

    logger.info("Início: %s", nome)

    inicio = perf_counter()

    try:
        resultado = funcao(*args)

    except Exception:
        duracao = perf_counter() - inicio

        logger.error(
            "Falha na etapa: %s | Duração: %.3f segundos",
            nome,
            duracao
        )

        raise

    duracao = perf_counter() - inicio

    logger.info(
        "Conclusão: %s | Duração: %.3f segundos",
        nome,
        duracao
    )

    return resultado


def executar_pipeline():
    """Executa o pipeline com monitoramento operacional."""

    logger = configurar_logging()

    registros_importados = 0
    registros_validos = 0
    registros_pendentes = 0
    registros_aprovados = 0

    status_validacao = "REPROVADA"
    etapa_atual = "Inicialização"

    logger.info("=" * 60)
    logger.info("INÍCIO DA EXECUÇÃO DO PIPELINE DATASOLUTIONS")
    logger.info("=" * 60)

    print("=" * 60)
    print("DATASOLUTIONS - PIPELINE DE DADOS")
    print("=" * 60)

    try:

        # ETAPA 1 - Importação
        etapa_atual = "1/5 - Importação dos dados"

        print("\n[1/5] IMPORTAÇÃO DOS DADOS")
        print("-" * 60)

        df_original = executar_etapa(
            logger,
            etapa_atual,
            importar_dados
        )

        registros_importados = len(df_original)

        logger.debug(
            "Quantidade de registros importados: %d",
            registros_importados
        )

        print(f"Registros importados: {registros_importados}")

        # ETAPA 2 - Validação e auditoria
        etapa_atual = "2/5 - Validação da base original"

        def processar_validacao_original():

            print("\n[2/5] VALIDAÇÃO DA BASE ORIGINAL")
            print("-" * 60)

            resultados = validar_dados(df_original)

            print("\nAUDITORIA DOS DADOS ORIGINAIS")
            print("-" * 60)

            auditoria = auditar_dados(
                df_original,
                resultados
            )

            gerar_relatorio_auditoria(
                auditoria,
                ARQUIVO_RELATORIO_AUDITORIA
            )

            print("Auditoria concluída.")

            gerar_relatorio_original(
                df_original,
                resultados
            )

            print("Validação original concluída.")
            print(f"Relatório: {ARQUIVO_RELATORIO_ORIGINAL}")

            return resultados

        resultados_originais = executar_etapa(
            logger,
            etapa_atual,
            processar_validacao_original
        )

        # ETAPA 3 - Tratamento
        etapa_atual = "3/5 - Tratamento dos dados"

        print("\n[3/5] TRATAMENTO DOS DADOS")
        print("-" * 60)

        validos, pendentes = executar_etapa(
            logger,
            etapa_atual,
            tratar_dados,
            df_original
        )

        registros_validos = len(validos)
        registros_pendentes = len(pendentes)

        logger.debug(
            "Registros válidos: %d | Registros pendentes: %d",
            registros_validos,
            registros_pendentes
        )

        print(f"Registros originais: {registros_importados}")
        print(f"Registros válidos: {registros_validos}")
        print(f"Registros pendentes: {registros_pendentes}")

        print("\nArquivos gerados:")
        print("data/vendas_tratadas.csv")
        print("outputs/registros_pendentes.csv")

        # ETAPA 4 - Validação da base tratada
        etapa_atual = "4/5 - Validação da base tratada"

        print("\n[4/5] VALIDAÇÃO DA BASE TRATADA")
        print("-" * 60)

        def processar_validacao_tratada():

            df = importar_base_tratada()

            resultados = validar_base(df)

            aprovado = verificar_aprovacao(resultados)

            return df, resultados, aprovado

        df_tratado, resultados_tratados, aprovado = executar_etapa(
            logger,
            etapa_atual,
            processar_validacao_tratada
        )

        registros_aprovados = (
            len(df_tratado) if aprovado else 0
        )

        status_validacao = (
            "APROVADA" if aprovado else "REPROVADA"
        )

        print(f"Registros avaliados: {len(df_tratado)}")

        logger.debug(
            "Registros avaliados: %d | Aprovados: %d",
            len(df_tratado),
            registros_aprovados
        )

        # ETAPA 5 - Relatório final
        etapa_atual = "5/5 - Geração do relatório final"

        print("\n[5/5] GERAÇÃO DO RELATÓRIO FINAL")
        print("-" * 60)

        def processar_relatorio_final():

            relatorio = gerar_relatorio_tratado(
                df_tratado,
                resultados_tratados,
                aprovado
            )

            print(relatorio)

            print(
                f"\nRelatório salvo em: "
                f"{ARQUIVO_RELATORIO_TRATADO}"
            )

            print("\n" + "=" * 60)
            print("RESULTADO DO PIPELINE")
            print("=" * 60)

            if aprovado:
                print("STATUS: BASE TRATADA APROVADA")
            else:
                print("STATUS: BASE TRATADA REPROVADA")

            print(f"Registros processados: {registros_importados}")
            print(f"Registros aproveitados: {len(df_tratado)}")
            print(f"Registros pendentes: {registros_pendentes}")

            print("\nPipeline executado até o final.")
            print("A base original foi preservada.")
            print("=" * 60)

        executar_etapa(
            logger,
            etapa_atual,
            processar_relatorio_final
        )

        # Histórico CSV existente: preservado
        registrar_log(
            registros_importados,
            registros_validos,
            registros_pendentes,
            registros_aprovados,
            status_validacao,
            "SUCESSO",
            ""
        )

        logger.info(
            "Pipeline concluído com sucesso | "
            "Importados: %d | Válidos: %d | Pendentes: %d",
            registros_importados,
            registros_validos,
            registros_pendentes
        )

    except Exception as erro:

        logger.exception(
            "Exceção durante %s: %s",
            etapa_atual,
            erro
        )

        registrar_log(
            registros_importados,
            registros_validos,
            registros_pendentes,
            registros_aprovados,
            status_validacao,
            "ERRO",
            str(erro)
        )

        print("\n" + "=" * 60)
        print("ERRO NA EXECUÇÃO DO PIPELINE")
        print("=" * 60)

        print(f"Mensagem: {erro}")

        print("=" * 60)

        raise


if __name__ == "__main__":
    executar_pipeline()
