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
import socket
import subprocess
from unittest.mock import MagicMock, patch

from superset.utils.network import is_host_up, is_hostname_valid, is_port_open


@patch("superset.utils.network.socket.getaddrinfo")
@patch("superset.utils.network.socket.socket")
def test_is_port_open_success(
    mock_socket_cls: MagicMock, mock_getaddrinfo: MagicMock
) -> None:
    mock_getaddrinfo.return_value = [
        (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("127.0.0.1", 8080)),
    ]
    mock_sock = MagicMock()
    mock_socket_cls.return_value = mock_sock

    assert is_port_open("127.0.0.1", 8080) is True
    mock_sock.connect.assert_called_once_with(("127.0.0.1", 8080))
    mock_sock.shutdown.assert_called_once_with(socket.SHUT_RDWR)
    mock_sock.close.assert_called_once()


@patch("superset.utils.network.socket.getaddrinfo")
@patch("superset.utils.network.socket.socket")
def test_is_port_open_connection_refused(
    mock_socket_cls: MagicMock, mock_getaddrinfo: MagicMock
) -> None:
    mock_getaddrinfo.return_value = [
        (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("127.0.0.1", 8080)),
    ]
    mock_sock = MagicMock()
    mock_sock.connect.side_effect = OSError("Connection refused")
    mock_socket_cls.return_value = mock_sock

    assert is_port_open("127.0.0.1", 8080) is False
    mock_sock.close.assert_called_once()


@patch("superset.utils.network.socket.getaddrinfo")
@patch("superset.utils.network.socket.socket")
def test_is_port_open_multiple_addrs_first_fails(
    mock_socket_cls: MagicMock, mock_getaddrinfo: MagicMock
) -> None:
    mock_getaddrinfo.return_value = [
        (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("10.0.0.1", 80)),
        (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("10.0.0.2", 80)),
    ]
    mock_sock1 = MagicMock()
    mock_sock1.connect.side_effect = OSError("timeout")
    mock_sock2 = MagicMock()
    mock_socket_cls.side_effect = [mock_sock1, mock_sock2]

    assert is_port_open("example.com", 80) is True
    mock_sock1.close.assert_called_once()
    mock_sock2.close.assert_called_once()


@patch("superset.utils.network.socket.getaddrinfo")
def test_is_hostname_valid_resolves(mock_getaddrinfo: MagicMock) -> None:
    mock_getaddrinfo.return_value = [
        (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("93.184.216.34", 0)),
    ]
    assert is_hostname_valid("example.com") is True


@patch("superset.utils.network.socket.getaddrinfo")
def test_is_hostname_valid_fails(mock_getaddrinfo: MagicMock) -> None:
    mock_getaddrinfo.side_effect = socket.gaierror("Name resolution failed")
    assert is_hostname_valid("nonexistent.invalid") is False


@patch("superset.utils.network.subprocess.call")
def test_is_host_up_success(mock_call: MagicMock) -> None:
    mock_call.return_value = 0
    assert is_host_up("127.0.0.1") is True


@patch("superset.utils.network.subprocess.call")
def test_is_host_up_failure(mock_call: MagicMock) -> None:
    mock_call.return_value = 1
    assert is_host_up("192.0.2.1") is False


@patch("superset.utils.network.subprocess.call")
def test_is_host_up_timeout(mock_call: MagicMock) -> None:
    mock_call.side_effect = subprocess.TimeoutExpired(cmd="ping", timeout=5)
    assert is_host_up("192.0.2.1") is False
