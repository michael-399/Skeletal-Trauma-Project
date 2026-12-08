from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    s3_endpoint_url: str = "http://minio:9000"
    # Address the browser uses to reach MinIO. Presigned URLs are signed for this
    # host, because "minio" only resolves inside the Docker network.
    s3_public_endpoint_url: str | None = None
    s3_access_key: str
    s3_secret_key: str
    s3_bucket: str = "bone-photos"
    s3_region: str = "us-east-1"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

