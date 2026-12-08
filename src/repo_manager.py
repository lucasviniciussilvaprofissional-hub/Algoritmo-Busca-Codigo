import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urlparse


class RepoManager:
    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.base_dir = base_dir or (Path.home() / ".busca_repos")
        self.repos_dir = self.base_dir / "repos"
        self.registry_file = self.base_dir / "registry.json"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.repos_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def extrair_id_repositorio(url: str) -> str:
        """Extrai 'proprietario/nome' de uma URL pública do GitHub."""
        url_limpa = url.strip().rstrip("/")
        if url_limpa.endswith(".git"):
            url_limpa = url_limpa[:-4]

        parsed = urlparse(url_limpa)
        if parsed.scheme not in ("http", "https") or parsed.netloc.lower() != "github.com":
            raise ValueError(f"URL inválida (esperado repositório público do GitHub): {url}")

        partes = [p for p in parsed.path.split("/") if p]
        if len(partes) != 2:
            raise ValueError(f"URL deve apontar para 'github.com/proprietario/nome': {url}")

        proprietario, nome = partes
        if not re.match(r"^[\w.-]+$", proprietario) or not re.match(r"^[\w.-]+$", nome):
            raise ValueError(f"Identificador de repositório inválido: {proprietario}/{nome}")

        return f"{proprietario}/{nome}"

    def _carregar_registro(self) -> Dict[str, dict]:
        if not self.registry_file.exists():
            return {}
        try:
            with self.registry_file.open("r", encoding="utf-8") as f:
                dados = json.load(f)
            return dados if isinstance(dados, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}

    def _salvar_registro(self, registro: Dict[str, dict]) -> None:
        temp_file = self.registry_file.with_suffix(".tmp")
        with temp_file.open("w", encoding="utf-8") as f:
            json.dump(registro, f, indent=2, ensure_ascii=False)
        temp_file.replace(self.registry_file)

    def adicionar_repositorio(self, url: str) -> dict:
        """Clona o repositório localmente e o registra sem comprometer dados existentes."""
        repo_id = self.extrair_id_repositorio(url)
        registro = self._carregar_registro()

        if repo_id in registro:
            raise ValueError(f"Repositório '{repo_id}' já está cadastrado.")

        proprietario, nome = repo_id.split("/")
        destino = self.repos_dir / proprietario / nome

        if destino.exists():
            shutil.rmtree(destino, ignore_errors=True)
        destino.parent.mkdir(parents=True, exist_ok=True)

        try:
            subprocess.run(
                ["git", "clone", "--depth", "1", url.strip(), str(destino)],
                capture_output=True,
                text=True,
                check=True,
            )
            res_commit = subprocess.run(
                ["git", "-C", str(destino), "rev-parse", "HEAD"],
                capture_output=True,
                text=True,
                check=True,
            )
            commit_hash = res_commit.stdout.strip()
        except FileNotFoundError as exc:
            raise RuntimeError("Executável 'git' não encontrado no sistema.") from exc
        except subprocess.CalledProcessError as exc:
            if destino.exists():
                shutil.rmtree(destino, ignore_errors=True)
            erro = (exc.stderr or exc.stdout or "").strip()
            raise RuntimeError(f"Falha ao clonar '{url}': {erro}") from exc

        info = {
            "id": repo_id,
            "url": url.strip(),
            "local_path": str(destino),
            "commit": commit_hash,
        }
        registro[repo_id] = info
        self._salvar_registro(registro)
        return info

    def listar_repositorios(self) -> List[dict]:
        """Retorna os repositórios cadastrados localmente."""
        registro = self._carregar_registro()
        return list(registro.values())

    @staticmethod
    def listar_arquivos_versionados(repo_path: Path) -> List[str]:
        """Usa 'git ls-files -z' para obter caminhos relativos dos arquivos versionados."""
        if not repo_path.exists():
            raise RuntimeError(f"Diretório local do repositório não encontrado: {repo_path}")

        try:
            res = subprocess.run(
                ["git", "-C", str(repo_path), "ls-files", "-z"],
                capture_output=True,
                check=True,
            )
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(f"Falha ao listar arquivos em '{repo_path}'.") from exc

        itens = res.stdout.split(b"\x00")
        return [item.decode("utf-8", errors="surrogateescape") for item in itens if item]