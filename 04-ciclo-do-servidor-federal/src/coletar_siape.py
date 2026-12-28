"""Baixa o cadastro mensal de servidores do Portal da Transparência (camada bronze).

Uso: python src/coletar_siape.py <pasta_destino> 202412 202501 ...
     python src/coletar_siape.py <pasta_destino> --aposentados 202611

Nome, CPF e matrícula são descartados na leitura e nunca são gravados. O código do
servidor é trocado por um resumo criptográfico, usado só para comparar um mês com o outro.
"""
import hashlib
import os
import secrets
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

URL = "https://portaldatransparencia.gov.br/download-de-dados/servidores/{mes}_{tipo}"
COLUNAS = [
    "Id_SERVIDOR_PORTAL", "DESCRICAO_CARGO", "ORG_LOTACAO", "ORGSUP_LOTACAO",
    "TIPO_VINCULO", "SITUACAO_VINCULO", "REGIME_JURIDICO", "JORNADA_DE_TRABALHO",
    "DATA_INGRESSO_ORGAO", "DATA_DIPLOMA_INGRESSO_SERVICOPUBLICO", "UF_EXERCICIO",
]


def chave_secreta(pasta):
    """Chave aleatória local: sem ela, o resumo não pode ser refeito a partir do código público."""
    arquivo = pasta / ".chave"
    try:
        descritor = os.open(arquivo, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(descritor, "wb") as f:
            f.write(secrets.token_bytes(32))
    except FileExistsError:
        pass
    return arquivo.read_bytes()


def coletar(pasta, chave, mes, tipo="Servidores_SIAPE"):
    destino = pasta / f"tb_bronze_{tipo.lower()}_{mes}.parquet"
    if destino.exists():
        return f"{mes} já existe"
    with tempfile.TemporaryFile() as tmp:
        with requests.get(URL.format(mes=mes, tipo=tipo), stream=True, timeout=120) as r:
            r.raise_for_status()
            for bloco in r.iter_content(1 << 20):
                tmp.write(bloco)
        with zipfile.ZipFile(tmp) as z:
            nome = next(n for n in z.namelist() if n.endswith("Cadastro.csv"))
            with z.open(nome) as f:
                df = pd.read_csv(f, sep=";", encoding="latin-1", dtype="category",
                                 usecols=lambda c: c in COLUNAS, keep_default_na=False)
    codigos = {c: hashlib.blake2b(c.encode(), key=chave, digest_size=8).hexdigest()
               for c in df["Id_SERVIDOR_PORTAL"].cat.categories}
    df["Id_SERVIDOR_PORTAL"] = df["Id_SERVIDOR_PORTAL"].astype(str).map(codigos)
    df.insert(0, "ANO_MES", mes)
    df.to_parquet(destino, index=False)
    return f"{mes} {tipo}: {len(df):,} linhas"


if __name__ == "__main__":
    pasta, meses, tipo = Path(sys.argv[1]), sys.argv[2:], "Servidores_SIAPE"
    if meses[0] == "--aposentados":
        meses, tipo = meses[1:], "Aposentados_SIAPE"
    pasta.mkdir(parents=True, exist_ok=True)
    chave = chave_secreta(pasta)
    with ThreadPoolExecutor(2) as fila:
        for mensagem in fila.map(lambda m: coletar(pasta, chave, m, tipo), meses):
            print(mensagem, flush=True)
