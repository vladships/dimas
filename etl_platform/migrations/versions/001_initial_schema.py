"""Initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ETL Jobs table
    op.create_table(
        'etl_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('source_type', sa.String(length=100), nullable=False),
        sa.Column('source_resource', sa.String(length=255), nullable=False),
        sa.Column('sink_table', sa.String(length=255), nullable=False),
        sa.Column('mode', sa.String(length=50), nullable=False),
        sa.Column('schedule_cron', sa.String(length=100), nullable=True),
        sa.Column('enabled', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_etl_jobs_id'), 'etl_jobs', ['id'], unique=False)
    op.create_index(op.f('ix_etl_jobs_name'), 'etl_jobs', ['name'], unique=True)

    # ETL Job Runs table
    op.create_table(
        'etl_job_runs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('job_id', sa.Integer(), nullable=False),
        sa.Column('job_name', sa.String(length=255), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('mode', sa.String(length=50), nullable=False),
        sa.Column('triggered_by', sa.String(length=100), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('duration_ms', sa.BigInteger(), nullable=True),
        sa.Column('records_extracted', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('records_inserted', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('records_updated', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('records_skipped', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('records_failed', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('error_details', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['job_id'], ['etl_jobs.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_etl_job_runs_id'), 'etl_job_runs', ['id'], unique=False)
    op.create_index(op.f('ix_etl_job_runs_job_id'), 'etl_job_runs', ['job_id'], unique=False)
    op.create_index(op.f('ix_etl_job_runs_job_name'), 'etl_job_runs', ['job_name'], unique=False)
    op.create_index(op.f('ix_etl_job_runs_status'), 'etl_job_runs', ['status'], unique=False)

    # ETL Checkpoints table
    op.create_table(
        'etl_checkpoints',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('job_id', sa.Integer(), nullable=False),
        sa.Column('job_name', sa.String(length=255), nullable=False),
        sa.Column('checkpoint_type', sa.String(length=100), nullable=False),
        sa.Column('checkpoint_value', sa.Text(), nullable=False),
        sa.Column('last_run_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['job_id'], ['etl_jobs.id'], ),
        sa.ForeignKeyConstraint(['last_run_id'], ['etl_job_runs.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_etl_checkpoints_id'), 'etl_checkpoints', ['id'], unique=False)
    op.create_index(op.f('ix_etl_checkpoints_job_id'), 'etl_checkpoints', ['job_id'], unique=False)
    op.create_index(op.f('ix_etl_checkpoints_job_name'), 'etl_checkpoints', ['job_name'], unique=False)

    # NetSuite Transactions table
    op.create_table(
        'netsuite_transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('transaction_id', sa.String(length=100), nullable=False),
        sa.Column('transaction_type', sa.String(length=100), nullable=True),
        sa.Column('transaction_number', sa.String(length=100), nullable=True),
        sa.Column('customer_id', sa.String(length=100), nullable=True),
        sa.Column('customer_name', sa.String(length=255), nullable=True),
        sa.Column('status', sa.String(length=100), nullable=True),
        sa.Column('currency', sa.String(length=10), nullable=True),
        sa.Column('amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('tax_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('total_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('transaction_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_modified_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('attributes', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('etl_created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('etl_updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_netsuite_transactions_id'), 'netsuite_transactions', ['id'], unique=False)
    op.create_index(op.f('ix_netsuite_transactions_transaction_id'), 'netsuite_transactions', ['transaction_id'], unique=True)
    op.create_index(op.f('ix_netsuite_transactions_customer_id'), 'netsuite_transactions', ['customer_id'], unique=False)
    op.create_index('idx_netsuite_transactions_date', 'netsuite_transactions', ['transaction_date'], unique=False)
    op.create_index('idx_netsuite_transactions_modified', 'netsuite_transactions', ['last_modified_date'], unique=False)

    # NetSuite Customers table
    op.create_table(
        'netsuite_customers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('customer_id', sa.String(length=100), nullable=False),
        sa.Column('company_name', sa.String(length=255), nullable=True),
        sa.Column('first_name', sa.String(length=100), nullable=True),
        sa.Column('last_name', sa.String(length=100), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('phone', sa.String(length=50), nullable=True),
        sa.Column('address_line1', sa.String(length=255), nullable=True),
        sa.Column('address_line2', sa.String(length=255), nullable=True),
        sa.Column('city', sa.String(length=100), nullable=True),
        sa.Column('state', sa.String(length=100), nullable=True),
        sa.Column('postal_code', sa.String(length=20), nullable=True),
        sa.Column('country', sa.String(length=100), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='true'),
        sa.Column('status', sa.String(length=50), nullable=True),
        sa.Column('created_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_modified_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('attributes', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('etl_created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('etl_updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_netsuite_customers_id'), 'netsuite_customers', ['id'], unique=False)
    op.create_index(op.f('ix_netsuite_customers_customer_id'), 'netsuite_customers', ['customer_id'], unique=True)
    op.create_index(op.f('ix_netsuite_customers_email'), 'netsuite_customers', ['email'], unique=False)
    op.create_index(op.f('ix_netsuite_customers_last_modified_date'), 'netsuite_customers', ['last_modified_date'], unique=False)

    # GitHub Repositories table
    op.create_table(
        'github_repositories',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('repo_id', sa.BigInteger(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=512), nullable=False),
        sa.Column('owner_login', sa.String(length=255), nullable=True),
        sa.Column('owner_type', sa.String(length=50), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('url', sa.String(length=512), nullable=True),
        sa.Column('html_url', sa.String(length=512), nullable=True),
        sa.Column('homepage', sa.String(length=512), nullable=True),
        sa.Column('language', sa.String(length=100), nullable=True),
        sa.Column('private', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('fork', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('archived', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('disabled', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('stars_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('watchers_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('forks_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('open_issues_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('size_kb', sa.BigInteger(), nullable=True, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('pushed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('topics', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('attributes', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('etl_created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('etl_updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_github_repositories_id'), 'github_repositories', ['id'], unique=False)
    op.create_index(op.f('ix_github_repositories_repo_id'), 'github_repositories', ['repo_id'], unique=True)
    op.create_index(op.f('ix_github_repositories_full_name'), 'github_repositories', ['full_name'], unique=False)
    op.create_index(op.f('ix_github_repositories_owner_login'), 'github_repositories', ['owner_login'], unique=False)
    op.create_index(op.f('ix_github_repositories_language'), 'github_repositories', ['language'], unique=False)
    op.create_index(op.f('ix_github_repositories_updated_at'), 'github_repositories', ['updated_at'], unique=False)

    # GitHub Commits table
    op.create_table(
        'github_commits',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('commit_sha', sa.String(length=40), nullable=False),
        sa.Column('repo_id', sa.BigInteger(), nullable=False),
        sa.Column('repo_full_name', sa.String(length=512), nullable=False),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('author_name', sa.String(length=255), nullable=True),
        sa.Column('author_email', sa.String(length=255), nullable=True),
        sa.Column('author_login', sa.String(length=255), nullable=True),
        sa.Column('committer_name', sa.String(length=255), nullable=True),
        sa.Column('committer_email', sa.String(length=255), nullable=True),
        sa.Column('additions', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('deletions', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('total_changes', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('files_changed', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('commit_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('author_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('parent_shas', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('attributes', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('etl_created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('etl_updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_github_commits_id'), 'github_commits', ['id'], unique=False)
    op.create_index(op.f('ix_github_commits_commit_sha'), 'github_commits', ['commit_sha'], unique=False)
    op.create_index(op.f('ix_github_commits_repo_id'), 'github_commits', ['repo_id'], unique=False)
    op.create_index(op.f('ix_github_commits_repo_full_name'), 'github_commits', ['repo_full_name'], unique=False)
    op.create_index(op.f('ix_github_commits_author_login'), 'github_commits', ['author_login'], unique=False)
    op.create_index('idx_github_commits_repo_sha', 'github_commits', ['repo_id', 'commit_sha'], unique=True)
    op.create_index('idx_github_commits_date', 'github_commits', ['commit_date'], unique=False)


def downgrade() -> None:
    op.drop_table('github_commits')
    op.drop_table('github_repositories')
    op.drop_table('netsuite_customers')
    op.drop_table('netsuite_transactions')
    op.drop_table('etl_checkpoints')
    op.drop_table('etl_job_runs')
    op.drop_table('etl_jobs')
