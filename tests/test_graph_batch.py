from unittest.mock import Mock

import pandas as pd

from src.graph_construction import GraphConstructor


def test_incidents_use_one_database_query_for_the_batch():
    graph = GraphConstructor.__new__(GraphConstructor)
    graph.graph = Mock()
    incident = dict(
        description="synthetic outage",
        zone="Zone 1",
        asset_type="Router",
        asset_id="R1",
        timestamp="2026-11-20T12:00:00",
        priority="High",
        status="Open",
        resolution_summary=None,
    )
    graph.incidents_df = pd.DataFrame([dict(incident, incident_id=i) for i in ("I1", "I2")])

    graph.create_incident_nodes()

    graph.graph.run.assert_called_once()
    query = graph.graph.run.call_args.args[0]
    rows = graph.graph.run.call_args.kwargs["rows"]
    assert "UNWIND" in query
    assert [row["properties"]["incident_id"] for row in rows] == ["I1", "I2"]
    assert rows[0]["asset_unique_id"] == "R1_Router_Zone 1"
    assert rows[0]["properties"]["resolution_summary"] == ""
