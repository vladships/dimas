"""Pipeline configuration and registry."""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass


@dataclass
class PipelineConfig:
    """Configuration for a single pipeline."""

    name: str
    description: str
    source_type: str  # netsuite, github
    source_resource: str  # transactions, customers, repos, commits
    sink_table: str
    mode: str  # full, incremental
    schedule_cron: Optional[str] = None  # Cron expression or None for manual
    enabled: bool = True


# Define preconfigured pipelines
PIPELINES: Dict[str, PipelineConfig] = {
    "netsuite_transactions_full": PipelineConfig(
        name="netsuite_transactions_full",
        description="Full load of NetSuite transactions",
        source_type="netsuite",
        source_resource="transactions",
        sink_table="netsuite_transactions",
        mode="full",
        schedule_cron=None,  # Manual only
        enabled=True,
    ),
    "netsuite_transactions_incremental": PipelineConfig(
        name="netsuite_transactions_incremental",
        description="Incremental sync of NetSuite transactions",
        source_type="netsuite",
        source_resource="transactions",
        sink_table="netsuite_transactions",
        mode="incremental",
        schedule_cron="0 */4 * * *",  # Every 4 hours
        enabled=True,
    ),
    "netsuite_customers_full": PipelineConfig(
        name="netsuite_customers_full",
        description="Full load of NetSuite customers",
        source_type="netsuite",
        source_resource="customers",
        sink_table="netsuite_customers",
        mode="full",
        schedule_cron=None,  # Manual only
        enabled=True,
    ),
    "netsuite_customers_incremental": PipelineConfig(
        name="netsuite_customers_incremental",
        description="Incremental sync of NetSuite customers",
        source_type="netsuite",
        source_resource="customers",
        sink_table="netsuite_customers",
        mode="incremental",
        schedule_cron="0 */6 * * *",  # Every 6 hours
        enabled=True,
    ),
    "github_repos_full": PipelineConfig(
        name="github_repos_full",
        description="Full load of GitHub repositories",
        source_type="github",
        source_resource="repos",
        sink_table="github_repositories",
        mode="full",
        schedule_cron=None,  # Manual only
        enabled=True,
    ),
    "github_repos_incremental": PipelineConfig(
        name="github_repos_incremental",
        description="Incremental sync of GitHub repositories",
        source_type="github",
        source_resource="repos",
        sink_table="github_repositories",
        mode="incremental",
        schedule_cron="0 */2 * * *",  # Every 2 hours
        enabled=True,
    ),
    "github_commits_incremental": PipelineConfig(
        name="github_commits_incremental",
        description="Incremental sync of GitHub commits",
        source_type="github",
        source_resource="commits",
        sink_table="github_commits",
        mode="incremental",
        schedule_cron="0 * * * *",  # Every hour
        enabled=True,
    ),
}


def get_pipeline_config(name: str) -> Optional[PipelineConfig]:
    """Get pipeline configuration by name.

    Args:
        name: Pipeline name

    Returns:
        Pipeline configuration or None if not found
    """
    return PIPELINES.get(name)


def list_pipelines() -> List[PipelineConfig]:
    """Get list of all pipelines.

    Returns:
        List of pipeline configurations
    """
    return list(PIPELINES.values())


def get_scheduled_pipelines() -> List[PipelineConfig]:
    """Get list of pipelines with schedules.

    Returns:
        List of scheduled pipeline configurations
    """
    return [p for p in PIPELINES.values() if p.schedule_cron and p.enabled]
