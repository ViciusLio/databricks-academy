"""pytest setup. Pure Python tests need nothing. Spark tests need Databricks Connect and a profile."""
import pytest


@pytest.fixture(scope="session")
def spark():
    """A Spark session through Databricks Connect (the same approach as the default-python bundle template).
    The test is skipped when databricks-connect is not installed."""
    pytest.importorskip("databricks.connect")
    from databricks.connect import DatabricksSession

    return DatabricksSession.builder.getOrCreate()
