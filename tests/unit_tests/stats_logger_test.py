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
import logging
from unittest.mock import MagicMock

import pytest

from superset.stats_logger import (
    BaseStatsLogger,
    DummyStatsLogger,
    StatsdStatsLogger,
)


def test_base_stats_logger_default_prefix() -> None:
    logger = BaseStatsLogger()
    assert logger.prefix == "superset"


def test_base_stats_logger_custom_prefix() -> None:
    logger = BaseStatsLogger(prefix="custom")
    assert logger.prefix == "custom"


def test_base_stats_logger_key_with_prefix() -> None:
    logger = BaseStatsLogger(prefix="myapp")
    assert logger.key(".metric") == "myapp.metric"


def test_base_stats_logger_key_without_prefix() -> None:
    logger = BaseStatsLogger(prefix="")
    assert logger.key("metric") == "metric"


def test_base_stats_logger_incr_raises() -> None:
    logger = BaseStatsLogger()
    with pytest.raises(NotImplementedError):
        logger.incr("key")


def test_base_stats_logger_decr_raises() -> None:
    logger = BaseStatsLogger()
    with pytest.raises(NotImplementedError):
        logger.decr("key")


def test_base_stats_logger_timing_raises() -> None:
    logger = BaseStatsLogger()
    with pytest.raises(NotImplementedError):
        logger.timing("key", 1.0)


def test_base_stats_logger_gauge_raises() -> None:
    logger = BaseStatsLogger()
    with pytest.raises(NotImplementedError):
        logger.gauge("key", 1.0)


def test_dummy_stats_logger_incr(caplog: pytest.LogCaptureFixture) -> None:
    logger = DummyStatsLogger()
    with caplog.at_level(logging.DEBUG, logger="superset.stats_logger"):
        logger.incr("test_key")
    assert "test_key" in caplog.text


def test_dummy_stats_logger_decr(caplog: pytest.LogCaptureFixture) -> None:
    logger = DummyStatsLogger()
    with caplog.at_level(logging.DEBUG, logger="superset.stats_logger"):
        logger.decr("test_key")
    assert "test_key" in caplog.text


def test_dummy_stats_logger_timing(caplog: pytest.LogCaptureFixture) -> None:
    logger = DummyStatsLogger()
    with caplog.at_level(logging.DEBUG, logger="superset.stats_logger"):
        logger.timing("test_key", 42.5)
    assert "test_key" in caplog.text
    assert "42.5" in caplog.text


def test_dummy_stats_logger_gauge(caplog: pytest.LogCaptureFixture) -> None:
    logger = DummyStatsLogger()
    with caplog.at_level(logging.DEBUG, logger="superset.stats_logger"):
        logger.gauge("test_key", 99.0)
    assert "test_key" in caplog.text


def test_statsd_stats_logger_with_client() -> None:
    mock_client = MagicMock()
    logger = StatsdStatsLogger(statsd_client=mock_client)
    assert logger.client is mock_client


def test_statsd_stats_logger_default_params() -> None:
    logger = StatsdStatsLogger()
    assert logger.client is not None


def test_statsd_stats_logger_incr() -> None:
    mock_client = MagicMock()
    logger = StatsdStatsLogger(statsd_client=mock_client)
    logger.incr("my_counter")
    mock_client.incr.assert_called_once_with("my_counter")


def test_statsd_stats_logger_decr() -> None:
    mock_client = MagicMock()
    logger = StatsdStatsLogger(statsd_client=mock_client)
    logger.decr("my_counter")
    mock_client.decr.assert_called_once_with("my_counter")


def test_statsd_stats_logger_timing() -> None:
    mock_client = MagicMock()
    logger = StatsdStatsLogger(statsd_client=mock_client)
    logger.timing("my_timer", 123.45)
    mock_client.timing.assert_called_once_with("my_timer", 123.45)


def test_statsd_stats_logger_gauge() -> None:
    mock_client = MagicMock()
    logger = StatsdStatsLogger(statsd_client=mock_client)
    logger.gauge("my_gauge", 50.0)
    mock_client.gauge.assert_called_once_with("my_gauge", 50.0)
