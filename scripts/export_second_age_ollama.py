"""Export the completed incremental v4 adapter as a separate Ollama model."""
from scripts import export_knowledge_ollama as exporter


def main():
    exporter.RUN = exporter.ROOT / 'runs/second-age-incremental-v4-001'
    exporter.NAME = 'tokipona-second-age-v4'
    exporter.OUT = exporter.ROOT / 'models' / exporter.NAME
    exporter.EXPECTED_STEPS = 1100
    completed = exporter.read(exporter.RUN / 'completed.json')
    if not (completed.get('prior_adapter_tensor_identity_verified') is True
            and completed.get('adapter_weight_changes_verified') is True):
        raise ValueError('Verified incremental training from v3 is required')
    # The saved v4 adapter already contains the continued v3 weights.
    # Apply it once to the original base; do not also apply the old v3 adapter.
    exporter.main()


if __name__ == '__main__':
    main()
