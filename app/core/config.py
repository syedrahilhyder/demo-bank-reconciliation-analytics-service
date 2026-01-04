from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "demo-bank-reconciliation-analytics-service"
    port: int = 8096
    log_level: str = "INFO"

    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "demo_bank_recon"

    redis_uri: str = "redis://localhost:6379/0"

    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_group_id: str = "demo-bank-recon-group"

    account_base_url: str = "http://localhost:8081"
    ledger_base_url: str = "http://localhost:8082"
    payments_base_url: str = "http://localhost:8080"
    reporting_base_url: str = "http://localhost:8086"

    max_amount_diff_minor: int = 10

settings = Settings()
