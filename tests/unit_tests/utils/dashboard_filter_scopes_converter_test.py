# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
from unittest.mock import MagicMock

from superset.utils import json
from superset.utils.dashboard_filter_scopes_converter import (
    convert_filter_scopes,
    copy_filter_scopes,
)


def _make_filter_box(
    slice_id: int, params: dict[str, object] | None = None
) -> MagicMock:
    fb = MagicMock()
    fb.id = slice_id
    fb.params = json.dumps(params) if params else None
    return fb


def test_convert_filter_scopes_empty() -> None:
    result = convert_filter_scopes({}, [])
    assert result == {}


def test_convert_filter_scopes_date_filter() -> None:
    fb = _make_filter_box(1, {"date_filter": True})
    result = convert_filter_scopes({}, [fb])
    assert 1 in result
    assert "__time_range" in result[1]
    assert result[1]["__time_range"]["scope"] == ["ROOT_ID"]
    assert result[1]["__time_range"]["immune"] == []


def test_convert_filter_scopes_time_column_and_granularity() -> None:
    fb = _make_filter_box(
        2,
        {
            "show_sqla_time_column": True,
            "show_sqla_time_granularity": True,
        },
    )
    result = convert_filter_scopes({}, [fb])
    assert "__time_col" in result[2]
    assert "__time_grain" in result[2]


def test_convert_filter_scopes_filter_configs() -> None:
    fb = _make_filter_box(
        3,
        {"filter_configs": [{"column": "country"}, {"column": "city"}]},
    )
    result = convert_filter_scopes({}, [fb])
    assert "country" in result[3]
    assert "city" in result[3]


def test_convert_filter_scopes_immune_slices() -> None:
    json_metadata = {"filter_immune_slices": [10, 20]}
    fb = _make_filter_box(1, {"date_filter": True})
    result = convert_filter_scopes(json_metadata, [fb])
    immune = result[1]["__time_range"]["immune"]
    assert set(immune) == {10, 20}


def test_convert_filter_scopes_immune_by_column() -> None:
    json_metadata = {
        "filter_immune_slice_fields": {"5": ["country"]},
    }
    fb = _make_filter_box(1, {"filter_configs": [{"column": "country"}]})
    result = convert_filter_scopes(json_metadata, [fb])
    assert 5 in result[1]["country"]["immune"]


def test_convert_filter_scopes_no_params() -> None:
    fb = _make_filter_box(1, None)
    result = convert_filter_scopes({}, [fb])
    assert result == {}


def test_copy_filter_scopes_basic() -> None:
    old_to_new = {1: 100, 2: 200, 3: 300}
    old_scopes = {
        1: {
            "country": {"scope": ["ROOT_ID"], "immune": [2, 3]},
        }
    }
    result = copy_filter_scopes(old_to_new, old_scopes)
    assert "100" in result
    assert result["100"]["country"]["immune"] == [200, 300]


def test_copy_filter_scopes_missing_mapping() -> None:
    old_to_new = {1: 100}
    old_scopes = {
        99: {
            "col": {"scope": ["ROOT_ID"], "immune": []},
        }
    }
    result = copy_filter_scopes(old_to_new, old_scopes)
    assert result == {}


def test_copy_filter_scopes_partial_immune_mapping() -> None:
    old_to_new = {1: 100, 2: 200}
    old_scopes = {
        1: {
            "col": {"scope": ["ROOT_ID"], "immune": [2, 999]},
        }
    }
    result = copy_filter_scopes(old_to_new, old_scopes)
    assert result["100"]["col"]["immune"] == [200]
