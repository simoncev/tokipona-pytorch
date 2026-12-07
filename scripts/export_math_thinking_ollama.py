"""Export the verified incremental v9 adapter as a separate Ollama model."""
import os

for key in ('VSCMD_SKIP_SENDTELEMETRY', 'DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[key] = '1'

from scripts import export_knowledge_ollama as exporter


def main():
    exporter.RUN = exporter.ROOT / 'runs/math-thinking-incremental-v9-001'
    exporter.NAME = 'tokipona-math-thinking-v9'
    exporter.OUT = exporter.ROOT / 'models' / exporter.NAME
    exporter.EXPECTED_STEPS = 1440
    completed = exporter.read(exporter.RUN / 'completed.json')
    run = exporter.read(exporter.RUN / 'run.json')
    if not all(record.get(key) is True for record in (completed, run) for key in (
            'prior_adapter_tensor_identity_verified', 'adapter_weight_changes_verified')):
        raise ValueError('Verified incremental training from v8 is required')
    # The saved v9 adapter contains the continued prior weights; apply it once.
    exporter.main()


if __name__ == '__main__':
    main()
