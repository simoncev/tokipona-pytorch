"""Export the verified incremental v10 adapter as a separate Ollama model."""
import os

for key in ('VSCMD_SKIP_SENDTELEMETRY', 'DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[key] = '1'

from scripts import export_knowledge_ollama as exporter


def main():
    exporter.RUN = exporter.ROOT / 'runs/operating-system-incremental-v10-001'
    exporter.NAME = 'tokipona-operating-system-v10'
    exporter.OUT = exporter.ROOT / 'models' / exporter.NAME
    exporter.EXPECTED_STEPS = 1590
    completed = exporter.read(exporter.RUN / 'completed.json')
    run = exporter.read(exporter.RUN / 'run.json')
    if not all(record.get(key) is True for record in (completed, run) for key in (
            'prior_adapter_tensor_identity_verified', 'adapter_weight_changes_verified')):
        raise ValueError('Verified incremental training from v9 is required')
    # The v10 adapter contains the continued earlier weights; apply it once.
    exporter.main()


if __name__ == '__main__':
    main()
