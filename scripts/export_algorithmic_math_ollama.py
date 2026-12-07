"""Export the verified incremental v8 adapter as a separate Ollama model."""
import os

for key in ('VSCMD_SKIP_SENDTELEMETRY', 'DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[key] = '1'

from scripts import export_knowledge_ollama as exporter


def main():
    exporter.RUN = exporter.ROOT / 'runs/algorithmic-math-incremental-v8-001'
    exporter.NAME = 'tokipona-algorithmic-math-v8'
    exporter.OUT = exporter.ROOT / 'models' / exporter.NAME
    exporter.EXPECTED_STEPS = 1290
    completed = exporter.read(exporter.RUN / 'completed.json')
    run = exporter.read(exporter.RUN / 'run.json')
    if not (completed.get('prior_adapter_tensor_identity_verified') is True
            and completed.get('adapter_weight_changes_verified') is True
            and run.get('prior_adapter_tensor_identity_verified') is True
            and run.get('adapter_weight_changes_verified') is True):
        raise ValueError('Verified incremental training from v7 is required')
    # v8 contains the continued v7/v6/v5/v4/v3 weights. Apply it once to the original base.
    exporter.main()


if __name__ == '__main__':
    main()
