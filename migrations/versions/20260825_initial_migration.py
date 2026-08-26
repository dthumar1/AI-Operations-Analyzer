"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2026-08-25 19:09:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create datasets table
    op.create_table(
        'datasets',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('source_type', sa.String(), nullable=False),
        sa.Column('file_name', sa.String(), nullable=False),
        sa.Column('row_count', sa.Integer(), nullable=True),
        sa.Column('valid_row_count', sa.Integer(), nullable=True),
        sa.Column('rejected_row_count', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_datasets_id'), 'datasets', ['id'], unique=False)
    
    # Create operational_records table
    op.create_table(
        'operational_records',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('dataset_id', sa.String(), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('site', sa.String(), nullable=False),
        sa.Column('department', sa.String(), nullable=False),
        sa.Column('processed_units', sa.Float(), nullable=True),
        sa.Column('planned_units', sa.Float(), nullable=True),
        sa.Column('labor_hours', sa.Float(), nullable=True),
        sa.Column('errors', sa.Integer(), nullable=True),
        sa.Column('sla_target', sa.Float(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['dataset_id'], ['datasets.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_operational_records_dataset_id'), 'operational_records', ['dataset_id'], unique=False)
    op.create_index(op.f('ix_operational_records_department'), 'operational_records', ['department'], unique=False)
    op.create_index(op.f('ix_operational_records_id'), 'operational_records', ['id'], unique=False)
    op.create_index(op.f('ix_operational_records_site'), 'operational_records', ['site'], unique=False)
    op.create_index(op.f('ix_operational_records_timestamp'), 'operational_records', ['timestamp'], unique=False)
    
    # Create analysis_runs table
    op.create_table(
        'analysis_runs',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('dataset_id', sa.String(), nullable=False),
        sa.Column('analysis_type', sa.String(), nullable=False),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('parameters', sa.JSON(), nullable=True),
        sa.Column('results', sa.JSON(), nullable=True),
        sa.Column('error_message', sa.String(), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['dataset_id'], ['datasets.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_analysis_runs_dataset_id'), 'analysis_runs', ['dataset_id'], unique=False)
    op.create_index(op.f('ix_analysis_runs_id'), 'analysis_runs', ['id'], unique=False)
    
    # Create kpi_results table
    op.create_table(
        'kpi_results',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('analysis_run_id', sa.String(), nullable=False),
        sa.Column('dataset_id', sa.String(), nullable=False),
        sa.Column('metric_name', sa.String(), nullable=False),
        sa.Column('metric_value', sa.Float(), nullable=True),
        sa.Column('site', sa.String(), nullable=True),
        sa.Column('department', sa.String(), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('additional_data', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['analysis_run_id'], ['analysis_runs.id'], ),
        sa.ForeignKeyConstraint(['dataset_id'], ['datasets.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_kpi_results_analysis_run_id'), 'kpi_results', ['analysis_run_id'], unique=False)
    op.create_index(op.f('ix_kpi_results_dataset_id'), 'kpi_results', ['dataset_id'], unique=False)
    op.create_index(op.f('ix_kpi_results_department'), 'kpi_results', ['department'], unique=False)
    op.create_index(op.f('ix_kpi_results_id'), 'kpi_results', ['id'], unique=False)
    op.create_index(op.f('ix_kpi_results_metric_name'), 'kpi_results', ['metric_name'], unique=False)
    op.create_index(op.f('ix_kpi_results_site'), 'kpi_results', ['site'], unique=False)
    op.create_index(op.f('ix_kpi_results_timestamp'), 'kpi_results', ['timestamp'], unique=False)
    
    # Create anomalies table
    op.create_table(
        'anomalies',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('analysis_run_id', sa.String(), nullable=False),
        sa.Column('dataset_id', sa.String(), nullable=False),
        sa.Column('metric_name', sa.String(), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('expected_value', sa.Float(), nullable=True),
        sa.Column('actual_value', sa.Float(), nullable=True),
        sa.Column('deviation_percent', sa.Float(), nullable=True),
        sa.Column('severity', sa.String(), nullable=False),
        sa.Column('detection_method', sa.String(), nullable=False),
        sa.Column('site', sa.String(), nullable=True),
        sa.Column('department', sa.String(), nullable=True),
        sa.Column('context_data', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['analysis_run_id'], ['analysis_runs.id'], ),
        sa.ForeignKeyConstraint(['dataset_id'], ['datasets.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_anomalies_analysis_run_id'), 'anomalies', ['analysis_run_id'], unique=False)
    op.create_index(op.f('ix_anomalies_dataset_id'), 'anomalies', ['dataset_id'], unique=False)
    op.create_index(op.f('ix_anomalies_department'), 'anomalies', ['department'], unique=False)
    op.create_index(op.f('ix_anomalies_id'), 'anomalies', ['id'], unique=False)
    op.create_index(op.f('ix_anomalies_metric_name'), 'anomalies', ['metric_name'], unique=False)
    op.create_index(op.f('ix_anomalies_severity'), 'anomalies', ['severity'], unique=False)
    op.create_index(op.f('ix_anomalies_site'), 'anomalies', ['site'], unique=False)
    op.create_index(op.f('ix_anomalies_timestamp'), 'anomalies', ['timestamp'], unique=False)
    
    # Create root_cause_results table
    op.create_table(
        'root_cause_results',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('analysis_run_id', sa.String(), nullable=False),
        sa.Column('dataset_id', sa.String(), nullable=False),
        sa.Column('anomaly_id', sa.String(), nullable=True),
        sa.Column('primary_anomaly', sa.String(), nullable=False),
        sa.Column('evidence', sa.JSON(), nullable=True),
        sa.Column('ai_summary', sa.Text(), nullable=True),
        sa.Column('potential_causes', sa.JSON(), nullable=True),
        sa.Column('recommendations', sa.JSON(), nullable=True),
        sa.Column('confidence', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['anomaly_id'], ['anomalies.id'], ),
        sa.ForeignKeyConstraint(['analysis_run_id'], ['analysis_runs.id'], ),
        sa.ForeignKeyConstraint(['dataset_id'], ['datasets.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_root_cause_results_analysis_run_id'), 'root_cause_results', ['analysis_run_id'], unique=False)
    op.create_index(op.f('ix_root_cause_results_anomaly_id'), 'root_cause_results', ['anomaly_id'], unique=False)
    op.create_index(op.f('ix_root_cause_results_dataset_id'), 'root_cause_results', ['dataset_id'], unique=False)
    op.create_index(op.f('ix_root_cause_results_id'), 'root_cause_results', ['id'], unique=False)
    
    # Create reports table
    op.create_table(
        'reports',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('dataset_id', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('report_type', sa.String(), nullable=False),
        sa.Column('date_range_start', sa.DateTime(timezone=True), nullable=True),
        sa.Column('date_range_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('filters', sa.JSON(), nullable=True),
        sa.Column('kpi_summary', sa.JSON(), nullable=True),
        sa.Column('best_metrics', sa.JSON(), nullable=True),
        sa.Column('worst_metrics', sa.JSON(), nullable=True),
        sa.Column('anomalies', sa.JSON(), nullable=True),
        sa.Column('root_cause_analysis', sa.JSON(), nullable=True),
        sa.Column('recommendations', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['dataset_id'], ['datasets.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reports_dataset_id'), 'reports', ['dataset_id'], unique=False)
    op.create_index(op.f('ix_reports_id'), 'reports', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_reports_id'), table_name='reports')
    op.drop_index(op.f('ix_reports_dataset_id'), table_name='reports')
    op.drop_table('reports')
    
    op.drop_index(op.f('ix_root_cause_results_id'), table_name='root_cause_results')
    op.drop_index(op.f('ix_root_cause_results_dataset_id'), table_name='root_cause_results')
    op.drop_index(op.f('ix_root_cause_results_anomaly_id'), table_name='root_cause_results')
    op.drop_index(op.f('ix_root_cause_results_analysis_run_id'), table_name='root_cause_results')
    op.drop_table('root_cause_results')
    
    op.drop_index(op.f('ix_anomalies_timestamp'), table_name='anomalies')
    op.drop_index(op.f('ix_anomalies_site'), table_name='anomalies')
    op.drop_index(op.f('ix_anomalies_severity'), table_name='anomalies')
    op.drop_index(op.f('ix_anomalies_metric_name'), table_name='anomalies')
    op.drop_index(op.f('ix_anomalies_id'), table_name='anomalies')
    op.drop_index(op.f('ix_anomalies_department'), table_name='anomalies')
    op.drop_index(op.f('ix_anomalies_dataset_id'), table_name='anomalies')
    op.drop_index(op.f('ix_anomalies_analysis_run_id'), table_name='anomalies')
    op.drop_table('anomalies')
    
    op.drop_index(op.f('ix_kpi_results_timestamp'), table_name='kpi_results')
    op.drop_index(op.f('ix_kpi_results_site'), table_name='kpi_results')
    op.drop_index(op.f('ix_kpi_results_metric_name'), table_name='kpi_results')
    op.drop_index(op.f('ix_kpi_results_id'), table_name='kpi_results')
    op.drop_index(op.f('ix_kpi_results_department'), table_name='kpi_results')
    op.drop_index(op.f('ix_kpi_results_dataset_id'), table_name='kpi_results')
    op.drop_index(op.f('ix_kpi_results_analysis_run_id'), table_name='kpi_results')
    op.drop_table('kpi_results')
    
    op.drop_index(op.f('ix_analysis_runs_id'), table_name='analysis_runs')
    op.drop_index(op.f('ix_analysis_runs_dataset_id'), table_name='analysis_runs')
    op.drop_table('analysis_runs')
    
    op.drop_index(op.f('ix_operational_records_timestamp'), table_name='operational_records')
    op.drop_index(op.f('ix_operational_records_site'), table_name='operational_records')
    op.drop_index(op.f('ix_operational_records_id'), table_name='operational_records')
    op.drop_index(op.f('ix_operational_records_department'), table_name='operational_records')
    op.drop_index(op.f('ix_operational_records_dataset_id'), table_name='operational_records')
    op.drop_table('operational_records')
    
    op.drop_index(op.f('ix_datasets_id'), table_name='datasets')
    op.drop_table('datasets')
