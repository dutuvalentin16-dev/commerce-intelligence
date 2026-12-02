"""Publish a read-only reporting snapshot only after successful pipeline validation."""
from __future__ import annotations

import argparse
import json
import os
import tempfile
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from commerce_pipeline.verify_metrics import verify
from commerce_pipeline.marketing import aggregate
from commerce_pipeline.generate_sample_data import generate, write_csv, TABLE_FIELDS


def require_synthetic_fixture(directory: Path) -> None:
    """Public exports are restricted to the canonical, deterministic demo fixture."""
    with tempfile.TemporaryDirectory() as temp:
        expected = Path(temp)
        write_csv(generate(), expected)
        for table in TABLE_FIELDS:
            name = f'{table}.csv'
            if not (directory / name).is_file() or (directory / name).read_bytes() != (expected / name).read_bytes():
                raise ValueError(f'Public export requires the canonical synthetic fixture: {name}')


def export(output: Path) -> None:
    results = json.loads(Path('target/run_results.json').read_text())['results']
    manifest = json.loads(Path('target/manifest.json').read_text())
    expected = {key for key, node in manifest['nodes'].items()
                if node['resource_type'] in ('model', 'test')
                and node.get('config', {}).get('materialized') != 'ephemeral'}
    actual = [r.get('unique_id') for r in results]
    if (not expected or len(actual) != len(expected) or set(actual) != expected
            or any(r['status'] not in ('success', 'pass') for r in results)):
        raise ValueError('Run a successful complete dbt build before exporting the demo')
    require_synthetic_fixture(Path('data/sample'))
    baseline = verify(Path('data/sample'))
    config = {'host': os.getenv('PGHOST', 'localhost'), 'port': int(os.getenv('PGPORT', '5434')),
              'dbname': os.getenv('PGDATABASE', 'commerce'), 'user': os.getenv('PGUSER', 'commerce'),
              'password': os.getenv('PGPASSWORD', 'commerce'), 'connect_timeout': 5}
    # Explicit aggregate allowlist: schema additions never leak into public JSON.
    tables = {'daily': ('mart_daily_sales', 'order_date', 'order_date, all_orders, paid_orders, cancelled_orders, refunded_orders, net_revenue, average_paid_order_value'),
              'channels': ('mart_channel_performance', 'net_revenue DESC, channel', 'channel, sessions, converted_sessions, net_revenue, conversion_rate'),
              'categories': ('mart_category_performance', 'net_revenue DESC, category', 'category, paid_units, net_revenue, estimated_product_margin'),
              'repeat': ('mart_customer_repeat', 'paying_customers', 'paying_customers, repeat_customers, repeat_customer_rate, total_customer_revenue')}
    payload = {'metadata': {'generated_at': datetime.now(UTC).isoformat(),
                            'commit': os.getenv('GITHUB_SHA', 'local-build'),
                            'mode': 'Verified synthetic reporting snapshot', 'baseline': baseline}}
    with psycopg.connect(**config, row_factory=dict_row) as conn:
        conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        for key, (table, order, columns) in tables.items():
            payload[key] = conn.execute(f'SELECT {columns} FROM analytics.{table} ORDER BY {order}').fetchall()
    payload['marketing'] = aggregate(Path('data/sample'))
    if payload['marketing']['total_revenue_cents'] != int(Decimal(baseline['revenue']) * 100):
        raise ValueError('Marketing revenue does not reconcile with source')
    def encode(value):
        if isinstance(value, Decimal):
            return float(value)
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        raise TypeError(type(value).__name__)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, default=encode, indent=2) + '\n', encoding='utf-8')
    print('Verified demo snapshot written:', output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('demo/data.json'))
    export(parser.parse_args().output)


if __name__ == '__main__':
    main()
