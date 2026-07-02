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
from unittest.mock import MagicMock, patch

import pytest

from superset.sql_validators import get_validator_by_name
from superset.sql_validators.base import BaseSQLValidator, SQLValidationAnnotation


def test_sql_validation_annotation_creation() -> None:
    annotation = SQLValidationAnnotation(
        message="Syntax error",
        line_number=5,
        start_column=10,
        end_column=20,
    )
    assert annotation.message == "Syntax error"
    assert annotation.line_number == 5
    assert annotation.start_column == 10
    assert annotation.end_column == 20


def test_sql_validation_annotation_to_dict() -> None:
    annotation = SQLValidationAnnotation(
        message="Unexpected token",
        line_number=3,
        start_column=1,
        end_column=5,
    )
    result = annotation.to_dict()
    assert result == {
        "line_number": 3,
        "start_column": 1,
        "end_column": 5,
        "message": "Unexpected token",
    }


def test_sql_validation_annotation_to_dict_none_values() -> None:
    annotation = SQLValidationAnnotation(
        message="Error",
        line_number=None,
        start_column=None,
        end_column=None,
    )
    result = annotation.to_dict()
    assert result == {
        "line_number": None,
        "start_column": None,
        "end_column": None,
        "message": "Error",
    }


def test_base_sql_validator_name() -> None:
    assert BaseSQLValidator.name == "BaseSQLValidator"


def test_base_sql_validator_validate_raises() -> None:
    mock_db = MagicMock()
    with pytest.raises(NotImplementedError):
        BaseSQLValidator.validate(
            sql="SELECT 1",
            catalog=None,
            schema=None,
            database=mock_db,
        )


def test_get_validator_by_name_presto() -> None:
    from superset.sql_validators.presto_db import PrestoDBSQLValidator

    result = get_validator_by_name("PrestoDBSQLValidator")
    assert result is PrestoDBSQLValidator


def test_get_validator_by_name_postgres() -> None:
    from superset.sql_validators.postgres import PostgreSQLValidator

    result = get_validator_by_name("PostgreSQLValidator")
    assert result is PostgreSQLValidator


def test_get_validator_by_name_unknown() -> None:
    result = get_validator_by_name("NonExistentValidator")
    assert result is None


@patch("superset.sql_validators.postgres.check_string")
def test_postgres_validator_valid_sql(mock_check: MagicMock) -> None:
    from superset.sql_validators.postgres import PostgreSQLValidator

    mock_check.return_value = (True, "")
    mock_db = MagicMock()
    annotations = PostgreSQLValidator.validate(
        sql="SELECT 1",
        catalog=None,
        schema=None,
        database=mock_db,
    )
    assert annotations == []
    mock_check.assert_called_once_with("SELECT 1", add_semicolon=True)


@patch("superset.sql_validators.postgres.check_string")
def test_postgres_validator_invalid_sql_with_line_number(
    mock_check: MagicMock,
) -> None:
    from superset.sql_validators.postgres import PostgreSQLValidator

    mock_check.return_value = (False, "line 3: syntax error at or near 'SELCT'")
    mock_db = MagicMock()
    annotations = PostgreSQLValidator.validate(
        sql="SELCT 1",
        catalog=None,
        schema=None,
        database=mock_db,
    )
    assert len(annotations) == 1
    assert annotations[0].line_number == 3
    assert annotations[0].message == "syntax error at or near 'SELCT'"


@patch("superset.sql_validators.postgres.check_string")
def test_postgres_validator_invalid_sql_without_line_number(
    mock_check: MagicMock,
) -> None:
    from superset.sql_validators.postgres import PostgreSQLValidator

    mock_check.return_value = (False, "some generic error")
    mock_db = MagicMock()
    annotations = PostgreSQLValidator.validate(
        sql="bad sql",
        catalog=None,
        schema=None,
        database=mock_db,
    )
    assert len(annotations) == 1
    assert annotations[0].line_number is None
    assert annotations[0].message == "some generic error"
    assert annotations[0].start_column is None
    assert annotations[0].end_column is None
