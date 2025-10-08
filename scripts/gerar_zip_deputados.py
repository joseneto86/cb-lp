#!/usr/bin/env python3
import argparse
import csv
import io
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Tuple

import requests
from PIL import Image, ImageDraw, ImageFont
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API_BASE = "https://dadosabertos.camara.leg.br/api/v2"
HEADERS = {"Accept": "application/json", "User-Agent": "zip-deputados/1.0"}
REQUEST_TIMEOUT = 20


def build_session() -> requests.Session:
    session = requests.Session()
    retries = Retry(
        total=5,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retries, pool_connections=100, pool_maxsize=100)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers.update(HEADERS)
    return session


def fetch_json(session: requests.Session, url: str, params: Dict = None) -> Dict:
    resp = session.get(url, params=params, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def fetch_all_deputies(session: requests.Session) -> List[Dict]:
    deputies: List[Dict] = []
    page = 1
    while True:
        data = fetch_json(
            session,
            f"{API_BASE}/deputados",
            params={"pagina": page, "itens": 100, "ordem": "ASC", "ordenarPor": "nome"},
        )
        deputies.extend(data.get("dados", []))
        has_next = any(link.get("rel") == "next" for link in data.get("links", []))
        if not has_next:
            break
        page += 1
    return deputies


def fetch_deputy_details(session: requests.Session, dep_id: int) -> Tuple[str, str, str, str, str]:
    # Returns: (nome, partido, uf, data_nasc, url_foto)
    data = fetch_json(session, f"{API_BASE}/deputados/{dep_id}")
    dados = data.get("dados", {})
    ultimo = dados.get("ultimoStatus", {})
    nome = ultimo.get("nome") or dados.get("nomeCivil") or ""
    partido = ultimo.get("siglaPartido") or ""
    uf = ultimo.get("siglaUf") or ""
    data_nasc = dados.get("dataNascimento") or ""
    url_foto = ultimo.get("urlFoto") or ""
    return nome, partido, uf, data_nasc, url_foto


def fetch_deputy_terms_count(session: requests.Session, dep_id: int) -> int:
    data = fetch_json(session, f"{API_BASE}/deputados/{dep_id}/legislaturas")
    return len(data.get("dados", []))


def collect_records(session: requests.Session) -> List[Dict]:
    base_list = fetch_all_deputies(session)

    def worker(dep: Dict) -> Dict:
        dep_id = dep.get("id")
        try:
            nome, partido, uf, data_nasc, url_foto = fetch_deputy_details(session, dep_id)
        except Exception:
            # fallback to list data if details fail
            nome = dep.get("nome", "")
            partido = dep.get("siglaPartido", "")
            uf = dep.get("siglaUf", "")
            data_nasc = ""
            url_foto = dep.get("urlFoto", "")
        try:
            mandatos = fetch_deputy_terms_count(session, dep_id)
        except Exception:
            mandatos = 0
        return {
            "id": dep_id,
            "nome": nome or dep.get("nome", ""),
            "partido": partido,
            "uf": uf,
            "data_nascimento": data_nasc,
            "mandatos": mandatos,
            "url_foto": url_foto or dep.get("urlFoto", ""),
        }

    records: List[Dict] = []
    with ThreadPoolExecutor(max_workers=16) as executor:
        futures = [executor.submit(worker, dep) for dep in base_list]
        for fut in as_completed(futures):
            records.append(fut.result())

    # Ordena por nome ASC
    records.sort(key=lambda r: (r["nome"].casefold(), r["id"]))
    return records


def generate_csv_bytes(records: List[Dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    # Sem cabeçalho: linha 1 deve ser o primeiro deputado
    for r in records:
        writer.writerow([
            r["nome"],
            r["partido"],
            r["uf"],
            r["data_nascimento"],
            r["mandatos"],
        ])
    return buf.getvalue().encode("utf-8")


def make_placeholder_png(size: int = 256) -> bytes:
    img = Image.new("RGB", (size, size), color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    text = "Sem foto"
    # rough centering without relying on fonts availability
    text_w, text_h = draw.textlength(text), 14
    draw.text(((size - text_w) / 2, (size - text_h) / 2), text, fill=(80, 80, 80))
    out = io.BytesIO()
    img.save(out, format="PNG", optimize=True)
    return out.getvalue()


def fetch_and_convert_png(session: requests.Session, url: str) -> bytes:
    if not url:
        return make_placeholder_png()
    try:
        resp = session.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        img_bytes = io.BytesIO(resp.content)
        with Image.open(img_bytes) as img:
            # Convert to RGB to avoid palette/alpha issues
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA" if "A" in img.mode else "RGB")
            out = io.BytesIO()
            img.save(out, format="PNG", optimize=True)
            return out.getvalue()
    except Exception:
        return make_placeholder_png()


def build_zip(records: List[Dict], output_path: str) -> None:
    import zipfile

    csv_bytes = generate_csv_bytes(records)

    # Baixa e converte as imagens em paralelo e escreve no zip
    session = build_session()

    # Pré-coleta das imagens em paralelo
    def img_worker(idx_and_url: Tuple[int, str]) -> Tuple[int, bytes]:
        idx, url = idx_and_url
        data = fetch_and_convert_png(session, url)
        return idx, data

    index_and_urls: List[Tuple[int, str]] = [(i + 1, r["url_foto"]) for i, r in enumerate(records)]

    images: List[Tuple[int, bytes]] = []
    with ThreadPoolExecutor(max_workers=16) as executor:
        futures = [executor.submit(img_worker, iu) for iu in index_and_urls]
        for fut in as_completed(futures):
            images.append(fut.result())

    # Ordena por índice para escrita consistente
    images.sort(key=lambda t: t[0])

    with zipfile.ZipFile(output_path, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("deputados.csv", csv_bytes)
        for idx, img_bytes in images:
            zf.writestr(f"fotos/{idx}.png", img_bytes)


def main():
    parser = argparse.ArgumentParser(description="Gera zip com CSV e fotos dos deputados atuais")
    parser.add_argument("--saida", "--output", dest="saida", default="deputados.zip", help="Caminho do arquivo .zip de saída")
    args = parser.parse_args()

    session = build_session()
    print("Coletando lista de deputados...", file=sys.stderr)
    records = collect_records(session)
    print(f"Total de deputados: {len(records)}", file=sys.stderr)

    print("Gerando arquivo zip (isto pode levar alguns minutos)...", file=sys.stderr)
    build_zip(records, args.saida)
    print(f"Arquivo gerado: {args.saida}", file=sys.stderr)


if __name__ == "__main__":
    main()
