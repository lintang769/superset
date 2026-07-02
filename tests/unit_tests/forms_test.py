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
from wtforms import Form

from superset.forms import (
    CommaSeparatedListField,
    filter_not_empty_values,
    JsonListField,
)


class JsonListForm(Form):
    field = JsonListField()


class CommaSeparatedForm(Form):
    field = CommaSeparatedListField()


def test_json_list_field_value_empty() -> None:
    form = JsonListForm()
    form.field.data = []
    assert form.field._value() == "[]"


def test_json_list_field_value_with_data() -> None:
    form = JsonListForm()
    form.field.data = ["a", "b", "c"]
    assert form.field._value() == '["a", "b", "c"]'


def test_json_list_field_process_formdata_valid() -> None:
    form = JsonListForm()
    form.field.process_formdata(['["x", "y"]'])
    assert form.field.data == ["x", "y"]


def test_json_list_field_process_formdata_empty_string() -> None:
    form = JsonListForm()
    form.field.process_formdata([""])
    assert form.field.data == []


def test_json_list_field_process_formdata_empty_list() -> None:
    form = JsonListForm()
    form.field.process_formdata([])
    assert form.field.data == []


def test_comma_separated_list_field_value_empty() -> None:
    form = CommaSeparatedForm()
    form.field.data = []
    assert form.field._value() == ""


def test_comma_separated_list_field_value_with_data() -> None:
    form = CommaSeparatedForm()
    form.field.data = ["a", "b", "c"]
    assert form.field._value() == "a, b, c"


def test_comma_separated_list_field_value_single() -> None:
    form = CommaSeparatedForm()
    form.field.data = ["only"]
    assert form.field._value() == "only"


def test_comma_separated_list_field_process_formdata_valid() -> None:
    form = CommaSeparatedForm()
    form.field.process_formdata(["a, b, c"])
    assert form.field.data == ["a", "b", "c"]


def test_comma_separated_list_field_process_formdata_strips_whitespace() -> None:
    form = CommaSeparatedForm()
    form.field.process_formdata(["  x  ,  y  ,  z  "])
    assert form.field.data == ["x", "y", "z"]


def test_comma_separated_list_field_process_formdata_empty_list() -> None:
    form = CommaSeparatedForm()
    form.field.process_formdata([])
    assert form.field.data == []


def test_filter_not_empty_values_none() -> None:
    assert filter_not_empty_values(None) is None


def test_filter_not_empty_values_empty_list() -> None:
    assert filter_not_empty_values([]) is None


def test_filter_not_empty_values_all_empty() -> None:
    assert filter_not_empty_values(["", 0, None, False]) is None


def test_filter_not_empty_values_mixed() -> None:
    assert filter_not_empty_values(["a", "", "b", None]) == ["a", "b"]


def test_filter_not_empty_values_all_valid() -> None:
    assert filter_not_empty_values(["a", "b"]) == ["a", "b"]
