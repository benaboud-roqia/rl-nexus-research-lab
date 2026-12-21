from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ROOT / ".env"), extra="ignore")

    nexus_host: str = "0.0.0.0"
    nexus_port: int = 8000
    nexus_database_url: str = f"sqlite:///{(ROOT / 'data' / 'nexus.db').as_posix()}"
    nexus_experiments_dir: Path = ROOT / "experiments"
    nexus_runs_dir: Path = ROOT / "runs"
    nexus_cors_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"
    )
    nexa_provider: str = "local"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-haiku-latest"
    nexus_default_device: str = "cpu"

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.nexus_cors_origins.split(",") if o.strip()]


settings = Settings()
