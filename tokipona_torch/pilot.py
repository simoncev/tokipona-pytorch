"""Compatibility imports for 0.1 callers."""
from .shared.generation import generate_answer
from .training.pilot import (
    PilotConfig, batch_for, dump, main, run_pilot, validate_split_rows, validation_loss,
)

if __name__ == '__main__':
    main()
