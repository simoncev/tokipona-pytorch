"""Export Book 29 using the shared verified CPU/Q8_0 pipeline."""
from scripts import export_knowledge_ollama as exporter

if __name__ == '__main__':
    exporter.RUN = exporter.ROOT / 'runs/think-algorithms-incremental-v1-001'
    exporter.NAME = 'tokipona-think-algorithms-v1'
    exporter.OUT = exporter.ROOT / 'models' / exporter.NAME
    exporter.EXPECTED_STEPS = 1856
    exporter.main()
