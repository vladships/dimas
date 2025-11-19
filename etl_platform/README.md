# Enterprise ETL & Data Sync Platform

A production-ready, enterprise-grade ETL (Extract, Transform, Load) platform that connects to external SaaS systems (NetSuite, GitHub) and synchronizes data into PostgreSQL with full observability, resilience, and extensibility.

## Features

- **Multi-Source Data Integration**: Pre-built connectors for NetSuite and GitHub with easy extensibility for new sources
- **Flexible ETL Pipelines**: Support for both full and incremental data synchronization
- **Task Orchestration**: Celery-based distributed task queue with scheduling
- **REST API**: FastAPI-powered API for pipeline management and monitoring
- **Web Dashboard**: User-friendly interface for managing pipelines and viewing job history
- **CLI Tool**: Command-line interface for administrative tasks
- **Observability**: Comprehensive logging, metrics, and job tracking
- **Resilience**: Automatic retries, rate limiting, and error handling
- **Containerized**: Docker-based deployment for easy setup and scaling

## Architecture

```
┌─────────────────┐
│   Data Sources  │
│  (NetSuite,     │
│   GitHub, etc)  │
└────────┬────────┘
         │
         │ Extract
         ▼
┌─────────────────┐      ┌─────────────────┐
│   Extractors    │      │   Normalizers   │
│  (API Clients)  │─────▶│  (Transform)    │
└─────────────────┘      └────────┬────────┘
                                  │
                                  │ Load
                                  ▼
                         ┌─────────────────┐
                         │   PostgreSQL    │
                         │   (Data Sink)   │
                         └─────────────────┘

┌──────────────────────────────────────────────┐
│           Orchestration Layer                │
│  ┌──────────┐  ┌───────────┐  ┌──────────┐ │
│  │ FastAPI  │  │  Celery   │  │   CLI    │ │
│  │   API    │  │  Workers  │  │   Tool   │ │
│  └──────────┘  └───────────┘  └──────────┘ │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│          Infrastructure Layer                 │
│  ┌──────────┐  ┌───────────┐  ┌──────────┐ │
│  │PostgreSQL│  │   Redis   │  │  Celery  │ │
│  │ Database │  │  (Broker) │  │   Beat   │ │
│  └──────────┘  └───────────┘  └──────────┘ │
└──────────────────────────────────────────────┘
```

## Data Flow

1. **Extract**: API clients fetch data from external sources (NetSuite, GitHub)
2. **Transform**: Normalizers clean and standardize data into common schemas
3. **Load**: Loaders use PostgreSQL upsert logic to insert/update data
4. **Track**: Job runs, checkpoints, and metrics are recorded for observability

## Project Structure

```
etl_platform/
├── app/
│   ├── api/              # FastAPI REST API endpoints
│   │   ├── main.py       # Main application
│   │   ├── health.py     # Health check endpoints
│   │   ├── pipelines.py  # Pipeline management
│   │   ├── jobs.py       # Job run tracking
│   │   ├── checkpoints.py# Checkpoint management
│   │   └── metrics.py    # Metrics endpoints
│   ├── core/             # Core configuration
│   │   └── config.py     # Pydantic settings
│   ├── db/               # Database configuration
│   │   └── base.py       # SQLAlchemy setup
│   ├── models/           # SQLAlchemy models
│   │   ├── etl_jobs.py
│   │   ├── etl_job_runs.py
│   │   ├── etl_checkpoints.py
│   │   ├── netsuite_transactions.py
│   │   ├── netsuite_customers.py
│   │   ├── github_repositories.py
│   │   └── github_commits.py
│   ├── pipelines/        # Pipeline orchestration
│   │   ├── config.py     # Pipeline configurations
│   │   └── runner.py     # Pipeline execution logic
│   ├── sources/          # Data source connectors
│   │   ├── netsuite/     # NetSuite integration
│   │   │   ├── client.py
│   │   │   ├── extractors.py
│   │   │   └── normalizers.py
│   │   └── github/       # GitHub integration
│   │       ├── client.py
│   │       ├── extractors.py
│   │       └── normalizers.py
│   ├── sinks/            # Data sinks
│   │   └── postgres/     # PostgreSQL loaders
│   │       ├── loader.py
│   │       └── loaders.py
│   ├── scheduler/        # Celery task queue
│   │   ├── celery_app.py
│   │   └── tasks.py
│   ├── utils/            # Utilities
│   │   ├── logging_config.py
│   │   └── metrics.py
│   └── webui/            # Web dashboard
│       ├── dashboard.py
│       └── templates/
├── tests/                # Test suite
│   ├── unit/
│   └── integration/
├── migrations/           # Alembic database migrations
├── scripts/              # Helper scripts
├── config/               # Configuration files
├── cli.py                # CLI entry point
├── docker-compose.yml    # Docker Compose configuration
├── Dockerfile            # Docker image
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL 15+ (if running without Docker)
- Redis 7+ (if running without Docker)

### Using Docker (Recommended)

1. **Clone the repository**:
   ```bash
   cd etl_platform
   ```

2. **Create environment file**:
   ```bash
   cp .env.example .env
   ```

3. **Configure credentials** in `.env`:
   - Add your NetSuite OAuth credentials
   - Add your GitHub personal access token
   - Update other settings as needed

4. **Start all services**:
   ```bash
   docker-compose up -d
   ```

5. **Run database migrations**:
   ```bash
   docker-compose exec api alembic upgrade head
   ```

6. **Initialize database** (create pipeline jobs):
   ```bash
   docker-compose exec api python scripts/init_db.py
   ```

7. **Access the application**:
   - Dashboard: http://localhost:8000/dashboard
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

### Local Development (Without Docker)

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

3. **Start PostgreSQL and Redis**:
   ```bash
   # Install and start PostgreSQL
   # Install and start Redis
   ```

4. **Run migrations**:
   ```bash
   alembic upgrade head
   ```

5. **Initialize database**:
   ```bash
   python scripts/init_db.py
   ```

6. **Start the API server**:
   ```bash
   uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. **Start Celery worker** (in another terminal):
   ```bash
   celery -A app.scheduler.celery_app worker --loglevel=info
   ```

8. **Start Celery beat** (in another terminal):
   ```bash
   celery -A app.scheduler.celery_app beat --loglevel=info
   ```

## Configuration

All configuration is managed through environment variables defined in `.env`:

### Database Settings
```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=etl_user
POSTGRES_PASSWORD=etl_password
POSTGRES_DB=etl_platform
```

### NetSuite Settings
```env
NETSUITE_ACCOUNT_ID=TSTDRV123456
NETSUITE_CONSUMER_KEY=your_consumer_key
NETSUITE_CONSUMER_SECRET=your_consumer_secret
NETSUITE_TOKEN_KEY=your_token_key
NETSUITE_TOKEN_SECRET=your_token_secret
NETSUITE_BASE_URL=https://TSTDRV123456.suitetalk.api.netsuite.com
```

### GitHub Settings
```env
GITHUB_TOKEN=ghp_your_token_here
GITHUB_ORG=your_org
GITHUB_USER=your_username
```

### ETL Settings
```env
DEFAULT_BATCH_SIZE=1000
MAX_RETRIES=3
RETRY_BACKOFF_FACTOR=2.0
REQUEST_TIMEOUT=30
RATE_LIMIT_DELAY=1.0
```

## Usage

### Web Dashboard

Navigate to http://localhost:8000/dashboard to:
- View configured pipelines
- Trigger pipeline runs
- Monitor job execution
- View execution history and metrics

### REST API

#### List Pipelines
```bash
curl http://localhost:8000/pipelines
```

#### Trigger Pipeline Run
```bash
curl -X POST http://localhost:8000/pipelines/netsuite_transactions_incremental/run \
  -H "Content-Type: application/json" \
  -d '{"mode": "incremental"}'
```

#### Get Job Runs
```bash
curl http://localhost:8000/jobs?status=succeeded&limit=10
```

#### Get Job Details
```bash
curl http://localhost:8000/jobs/123
```

#### View Metrics
```bash
curl http://localhost:8000/metrics
```

### CLI Tool

```bash
# List all pipelines
python cli.py list-pipelines

# Run a pipeline
python cli.py run netsuite_transactions_incremental

# Run with mode override
python cli.py run netsuite_customers_full --mode full

# Show recent job runs
python cli.py show-jobs --status succeeded --limit 20

# Show checkpoints
python cli.py show-checkpoints

# System information
python cli.py info
```

## Preconfigured Pipelines

| Pipeline Name | Source | Sink | Mode | Schedule |
|--------------|--------|------|------|----------|
| `netsuite_transactions_full` | NetSuite Transactions | `netsuite_transactions` | Full | Manual |
| `netsuite_transactions_incremental` | NetSuite Transactions | `netsuite_transactions` | Incremental | Every 4 hours |
| `netsuite_customers_full` | NetSuite Customers | `netsuite_customers` | Full | Manual |
| `netsuite_customers_incremental` | NetSuite Customers | `netsuite_customers` | Incremental | Every 6 hours |
| `github_repos_full` | GitHub Repositories | `github_repositories` | Full | Manual |
| `github_repos_incremental` | GitHub Repositories | `github_repositories` | Incremental | Every 2 hours |
| `github_commits_incremental` | GitHub Commits | `github_commits` | Incremental | Every hour |

## Adding New Data Sources

### 1. Create Source Client

```python
# app/sources/mysource/client.py
class MySourceClient:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_records(self, last_modified: Optional[datetime] = None):
        # Implement API calls with pagination, retries, etc.
        pass
```

### 2. Create Extractor

```python
# app/sources/mysource/extractors.py
class MySourceExtractor:
    def __init__(self, client: MySourceClient):
        self.client = client

    def extract_full(self):
        raw_data = self.client.get_records()
        return [normalize_record(r) for r in raw_data]

    def extract_incremental(self, checkpoint: datetime):
        raw_data = self.client.get_records(last_modified=checkpoint)
        return [normalize_record(r) for r in raw_data]
```

### 3. Create Database Model

```python
# app/models/mysource_records.py
class MySourceRecord(Base):
    __tablename__ = "mysource_records"
    id = Column(Integer, primary_key=True)
    record_id = Column(String(100), unique=True, nullable=False)
    # ... other fields
```

### 4. Create Loader

```python
# app/sinks/postgres/loaders.py
class MySourceLoader:
    def __init__(self, session: Session):
        self.loader = PostgresLoader(session)

    def load(self, records: List[Dict]):
        return self.loader.load_data(
            model=MySourceRecord,
            records=records,
            unique_columns=["record_id"]
        )
```

### 5. Register Pipeline

```python
# app/pipelines/config.py
PIPELINES["mysource_data"] = PipelineConfig(
    name="mysource_data",
    description="Sync data from MySource",
    source_type="mysource",
    source_resource="records",
    sink_table="mysource_records",
    mode="incremental",
    schedule_cron="0 */1 * * *",  # Every hour
)
```

### 6. Add to Pipeline Runner

```python
# app/pipelines/runner.py
def _run_mysource_data(self, job, job_run, mode):
    extractor = MySourceExtractor()
    loader = MySourceLoader(self.session)

    if mode == "incremental":
        checkpoint = self._get_checkpoint(job)
        records = extractor.extract_incremental(checkpoint)
    else:
        records = extractor.extract_full()

    stats = loader.load(records)

    if mode == "incremental":
        self._update_checkpoint(job, job_run, datetime.utcnow().isoformat())

    return stats
```

## Database Schema

### ETL Metadata Tables

- `etl_jobs`: Pipeline configurations
- `etl_job_runs`: Execution history with metrics
- `etl_checkpoints`: Incremental sync state

### Data Tables

- `netsuite_transactions`: NetSuite transaction records
- `netsuite_customers`: NetSuite customer records
- `github_repositories`: GitHub repository metadata
- `github_commits`: GitHub commit history

All data tables include:
- Source-specific fields
- `attributes` JSONB column for flexible additional data
- `etl_created_at` and `etl_updated_at` for tracking

## Testing

```bash
# Run all tests
pytest

# Run unit tests only
pytest tests/unit/

# Run integration tests
pytest tests/integration/

# Run with coverage
pytest --cov=app tests/
```

## Monitoring and Observability

### Logging

Logs are output in JSON format (configurable) with structured fields:
- `timestamp`: ISO 8601 timestamp
- `level`: Log level (INFO, ERROR, etc.)
- `logger`: Logger name
- `message`: Log message
- `pipeline`: Pipeline name (when applicable)
- `job_run_id`: Job run ID (when applicable)

### Metrics

Metrics are available at:
- JSON: http://localhost:8000/metrics
- Prometheus: http://localhost:8000/metrics/prometheus

Key metrics:
- `jobs.{pipeline}.started`: Jobs started count
- `jobs.{pipeline}.succeeded`: Jobs succeeded count
- `jobs.{pipeline}.failed`: Jobs failed count
- `jobs.{pipeline}.records_processed`: Total records processed
- `jobs.{pipeline}.duration_seconds`: Job duration

### Health Checks

```bash
curl http://localhost:8000/health
```

Returns status of:
- API service
- PostgreSQL database
- Redis cache/queue

## Deployment

### Production Checklist

- [ ] Update `.env` with production credentials
- [ ] Set `ENVIRONMENT=production`
- [ ] Set `DEBUG=false`
- [ ] Configure proper PostgreSQL instance
- [ ] Set up Redis persistence
- [ ] Configure CORS origins in `app/api/main.py`
- [ ] Set up SSL/TLS for API
- [ ] Configure authentication/authorization
- [ ] Set up monitoring and alerting
- [ ] Configure backup strategy for PostgreSQL
- [ ] Review and adjust resource limits in `docker-compose.yml`

### Scaling

- **API**: Scale horizontally by running multiple API containers behind a load balancer
- **Workers**: Scale Celery workers by increasing replica count
- **Database**: Use PostgreSQL replication for read replicas
- **Redis**: Use Redis Cluster or Sentinel for high availability

## Troubleshooting

### Common Issues

**Database connection errors**:
- Verify PostgreSQL is running
- Check credentials in `.env`
- Ensure database exists

**Redis connection errors**:
- Verify Redis is running
- Check Redis host/port in `.env`

**Pipeline failures**:
- Check API credentials (NetSuite, GitHub)
- Review job run error messages in dashboard or API
- Check worker logs: `docker-compose logs worker`

**Rate limiting**:
- Adjust `RATE_LIMIT_DELAY` in `.env`
- Implement custom rate limiting logic in clients

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Support

For issues and questions:
- Open an issue on GitHub
- Check the documentation in `/docs`
- Review API documentation at http://localhost:8000/docs
