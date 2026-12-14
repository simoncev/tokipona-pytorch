"""Export Book 28 using the shared verified CPU/Q8_0 pipeline."""
from scripts import export_knowledge_ollama as exporter

if __name__ == '__main__':
    exporter.RUN = exporter.ROOT / 'runs/ai-history-incremental-v1-001'
    exporter.NAME = 'tokipona-ai-history-v1'
    exporter.OUT = exporter.ROOT / 'models' / exporter.NAME
    exporter.EXPECTED_STEPS = 1566
    exporter.main()
