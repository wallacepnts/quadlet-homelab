"""Builds the Brazilian Portuguese resources of SavaPage from i18n/pt_BR.txt.

    python3 pt_br.py <pt_BR.txt> <savapage-i18n-en jar> <output folder>

The text file has a `## <path of an English resource>` line, then `KEY translation` lines. The keys, their order and the files come from the
English jar of the same release, so a key that is missing from the translation stays English (SavaPage falls back to it) and a file is
written only when something of it is translated. The output is a tree to put in `savapage-i18n-pt_BR-<version>.jar`."""
import os
import sys
import zipfile
from xml.etree import ElementTree
from xml.sax.saxutils import escape

HEADER = ('<?xml version="1.0" encoding="UTF-8"?>\n<!--\nPortuguese (Brazil) translation of SavaPage, for the quadlet-homelab store.\n'
          'SPDX-License-Identifier: AGPL-3.0-or-later\n-->\n<!DOCTYPE properties SYSTEM "http://java.sun.com/dtd/properties.dtd">\n<properties>\n\n')


def main(texto, jar_en, saida):
    ingles = {}
    with zipfile.ZipFile(jar_en) as z:
        for nome in z.namelist():
            if nome.startswith("org/") and nome.endswith(".xml"):
                try:
                    raiz = ElementTree.fromstring(z.read(nome))
                except ElementTree.ParseError:
                    continue
                ingles[nome] = [(e.get("key"), e.text or "") for e in raiz.findall("entry")]
    traducao, atual = {}, None
    for linha in open(texto, encoding="utf-8").read().splitlines():
        if linha.startswith("## "):
            atual = "org/savapage/" + linha[3:].strip()
            traducao[atual] = {}
        elif linha.strip() and atual:
            chaves = sorted((k for k, _ in ingles.get(atual, [])), key=len, reverse=True)
            k = next((k for k in chaves if linha.startswith(k + " ")), None)
            if k is None:
                sys.exit(f"{atual}: no such key in the English file: {linha[:60]}")
            traducao[atual][k] = linha[len(k) + 1:]
    arquivos = entradas = 0
    for caminho, d in traducao.items():
        if not d:
            continue
        nome = (caminho[:-len(".properties.xml")] + "_pt_BR.properties.xml" if caminho.endswith(".properties.xml")
                else os.path.splitext(caminho)[0] + "_pt_BR.xml")
        destino = os.path.join(saida, nome)
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        with open(destino, "w", encoding="utf-8") as fh:
            fh.write(HEADER)
            for k, _ in ingles[caminho]:
                if k in d:
                    fh.write(f'    <entry key="{escape(k)}">{escape(d[k])}</entry>\n')
                    entradas += 1
            fh.write("\n</properties>\n")
        arquivos += 1
    print(f"pt_BR: {arquivos} files, {entradas} entries")


if __name__ == "__main__":
    main(*sys.argv[1:4])
