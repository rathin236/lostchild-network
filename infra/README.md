# infra

Local dev infrastructure.

```bash
docker compose up -d         # Postgres+PostGIS on 5432, Redis on 6379
docker compose ps            # confirm health
docker compose down -v       # stop and wipe volumes
```

Post-MVP this folder will hold Terraform/Bicep for Azure deployment (the
production target, given Azure AI Foundry is the LLM provider).
