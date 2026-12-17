"""What Docker Hub provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Docker Hub",
    dashboard=DashboardCard(widget_type="dockerhub", name="Docker Hub", category="DevOps", icon="container", env_prefix="DOCKERHUB"),
)
