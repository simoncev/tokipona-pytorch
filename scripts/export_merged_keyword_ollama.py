"""Export the verified fresh-base merged-book adapter as a separate Ollama model."""
import os

for key in ('VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[key]='1'

from scripts import export_knowledge_ollama as exporter


def main():
    exporter.RUN=exporter.ROOT/'runs/merged-keyword-base-v1-001'
    exporter.NAME='tokipona-merged-keyword-base-v1'
    exporter.OUT=exporter.ROOT/'models'/exporter.NAME
    exporter.EXPECTED_STEPS=6933
    completed=exporter.read(exporter.RUN/'completed.json')
    run=exporter.read(exporter.RUN/'run.json')
    observed=exporter.read(exporter.RUN/'sampling_observed.json')
    audit=exporter.read(exporter.RUN/'completion_audit.json')
    if not all(record.get(key) is True for record in (completed,run) for key in (
            'base_initialization_verified','adapter_weight_changes_verified','sampling_verified')):
        raise ValueError('Verified fresh-base initialization and training required')
    if run['protocol']['prior_custom_adapter_used'] is not False or run['protocol']['new_adapter'] is not True:
        raise ValueError('Expected a fresh adapter trained on the original base')
    if (observed['steps']!=6933 or observed['unique_training_rows']!=2311
            or observed['exact_schedule_match'] is not True or audit['status']!='passed'
            or not all(audit['checks'].values())
            or audit['adapter_sha256']!=exporter.sha(exporter.RUN/'adapter/adapter_model.safetensors')):
        raise ValueError('Completion audit and sampling verification must match the saved adapter')
    # Apply only this fresh-base adapter once to the original base checkpoint.
    exporter.main()


if __name__=='__main__': main()
