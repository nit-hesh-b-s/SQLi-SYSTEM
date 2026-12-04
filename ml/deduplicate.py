"""Public deduplication entry point; transformations retain traceable row IDs."""

from ml.preprocess import sanitize

__all__ = ["sanitize"]

if __name__ == "__main__":
    from ml.pipeline import stage

    for number in (8, 9, 10, 11):
        stage(number)
