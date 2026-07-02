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
import pytest

from superset.common.not_authorized_object import (
    NotAuthorizedException,
    NotAuthorizedObject,
)


def test_not_authorized_object_getattr_raises() -> None:
    obj = NotAuthorizedObject("access this resource")
    with pytest.raises(NotAuthorizedException, match="access this resource"):
        _ = obj.some_attribute


def test_not_authorized_object_getitem_raises() -> None:
    obj = NotAuthorizedObject("read this data")
    with pytest.raises(NotAuthorizedException, match="read this data"):
        _ = obj["some_key"]


def test_not_authorized_object_getattr_message() -> None:
    obj = NotAuthorizedObject("view the dashboard")
    with pytest.raises(NotAuthorizedException) as exc_info:
        _ = obj.name
    assert "The user is not authorized to view the dashboard" in str(exc_info.value)


def test_not_authorized_exception_default_message() -> None:
    exc = NotAuthorizedException()
    assert "The user is not authorized to " in str(exc)


def test_not_authorized_exception_with_message() -> None:
    exc = NotAuthorizedException("perform this action")
    assert "The user is not authorized to perform this action" in str(exc)


def test_not_authorized_exception_with_wrapped_exception() -> None:
    original = ValueError("original error")
    exc = NotAuthorizedException("do something", exception=original)
    assert "The user is not authorized to do something" in str(exc)


def test_not_authorized_exception_is_superset_exception() -> None:
    from superset.exceptions import SupersetException

    exc = NotAuthorizedException("test")
    assert isinstance(exc, SupersetException)
