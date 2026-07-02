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

from superset.constants import PASSWORD_MASK
from superset.utils.ssh_tunnel import (
    get_default_port,
    mask_password_info,
    unmask_password_info,
)


def test_mask_password_info_masks_password() -> None:
    tunnel = {"server_address": "host", "password": "secret123"}
    result = mask_password_info(tunnel)
    assert result["password"] == PASSWORD_MASK
    assert result["server_address"] == "host"


def test_mask_password_info_masks_private_key() -> None:
    tunnel = {"private_key": "-----BEGIN RSA KEY-----"}
    result = mask_password_info(tunnel)
    assert result["private_key"] == PASSWORD_MASK


def test_mask_password_info_masks_private_key_password() -> None:
    tunnel = {"private_key_password": "pk_pass"}
    result = mask_password_info(tunnel)
    assert result["private_key_password"] == PASSWORD_MASK


def test_mask_password_info_masks_all_sensitive_fields() -> None:
    tunnel = {
        "password": "pass",
        "private_key": "key",
        "private_key_password": "pk_pass",
        "server_address": "host",
    }
    result = mask_password_info(tunnel)
    assert result["password"] == PASSWORD_MASK
    assert result["private_key"] == PASSWORD_MASK
    assert result["private_key_password"] == PASSWORD_MASK
    assert result["server_address"] == "host"


def test_mask_password_info_no_sensitive_fields() -> None:
    tunnel = {"server_address": "host", "username": "user"}
    result = mask_password_info(tunnel)
    assert "password" not in result
    assert result["server_address"] == "host"


def test_unmask_password_info_restores_masked_password() -> None:
    tunnel = {"password": PASSWORD_MASK}
    model = MagicMock()
    model.password = "real_password"  # noqa: S105
    result = unmask_password_info(tunnel, model)
    assert result["password"] == "real_password"  # noqa: S105


def test_unmask_password_info_preserves_new_password() -> None:
    tunnel = {"password": "new_password"}  # noqa: S105
    model = MagicMock()
    model.password = "old_password"  # noqa: S105
    result = unmask_password_info(tunnel, model)
    assert result["password"] == "new_password"  # noqa: S105


def test_unmask_password_info_restores_all_masked() -> None:
    tunnel = {
        "password": PASSWORD_MASK,
        "private_key": PASSWORD_MASK,
        "private_key_password": PASSWORD_MASK,
    }
    model = MagicMock()
    model.password = "real_pass"  # noqa: S105
    model.private_key = "real_key"
    model.private_key_password = "real_pk_pass"  # noqa: S105
    result = unmask_password_info(tunnel, model)
    assert result["password"] == "real_pass"  # noqa: S105
    assert result["private_key"] == "real_key"
    assert result["private_key_password"] == "real_pk_pass"  # noqa: S105


def test_get_default_port_postgresql() -> None:
    assert get_default_port("postgresql") == 5432


def test_get_default_port_mysql() -> None:
    assert get_default_port("mysql") == 3306


def test_get_default_port_oracle() -> None:
    assert get_default_port("oracle") == 1521


def test_get_default_port_mssql() -> None:
    assert get_default_port("mssql") == 1433


def test_get_default_port_unknown() -> None:
    assert get_default_port("unknown_db") is None
