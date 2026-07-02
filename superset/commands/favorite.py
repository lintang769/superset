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
from __future__ import annotations

import logging
from functools import partial
from typing import Any

from flask_appbuilder.models.sqla import Model

from superset.commands.base import BaseCommand
from superset.commands.exceptions import CommandException
from superset.daos.base import BaseDAO
from superset.utils.decorators import on_error, transaction

logger = logging.getLogger(__name__)


class BaseAddFavoriteCommand(BaseCommand):
    """
    Base class for commands that add a resource to a user's favorites.

    Subclasses must set:
        dao: the DAO class (must have ``find_by_id`` and ``add_favorite``)
        not_found_error: exception to raise when the resource is missing
        fave_error: exception to raise on transaction failure
    """

    dao: type[BaseDAO[Any]]
    not_found_error: type[CommandException]
    fave_error: type[CommandException]

    def __init__(self, resource_id: int) -> None:
        self._resource_id = resource_id
        self._resource: Model | None = None

    @transaction(on_error=partial(on_error, reraise=CommandException))
    def run(self) -> None:
        self.validate()
        if self._resource:
            return self.dao.add_favorite(self._resource)
        return None

    def validate(self) -> None:
        resource = self.dao.find_by_id(self._resource_id)
        if not resource:
            raise self.not_found_error()
        self._resource = resource


class BaseRemoveFavoriteCommand(BaseCommand):
    """
    Base class for commands that remove a resource from a user's favorites.

    Subclasses must set:
        dao: the DAO class (must have ``find_by_id`` and ``remove_favorite``)
        not_found_error: exception to raise when the resource is missing
        unfave_error: exception to raise on transaction failure
    """

    dao: type[BaseDAO[Any]]
    not_found_error: type[CommandException]
    unfave_error: type[CommandException]

    def __init__(self, resource_id: int) -> None:
        self._resource_id = resource_id
        self._resource: Model | None = None

    @transaction(on_error=partial(on_error, reraise=CommandException))
    def run(self) -> None:
        self.validate()
        if self._resource:
            return self.dao.remove_favorite(self._resource)
        return None

    def validate(self) -> None:
        resource = self.dao.find_by_id(self._resource_id)
        if not resource:
            raise self.not_found_error()
        self._resource = resource
