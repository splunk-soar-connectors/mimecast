# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
from unittest.mock import patch

import pytest

from src.app import app
from src.consts import MIMECAST_API_PATH_URL_GET_ALL
from src.models import AddMemberParams, Asset


@pytest.fixture
def mimecast_asset():
    return Asset(
        client_id="fixture", client_secret="fixture"
    )  # pragma: allowlist secret


def test_registered_connectivity_requests_a_fresh_token(mimecast_asset):
    connectivity = app.actions_manager.get_action("test_connectivity")
    assert connectivity is not None

    with (
        patch.object(app, "_asset", mimecast_asset, create=True),
        patch("src.actions.test_connectivity.make_rest_call") as request,
        patch.object(app.actions_manager, "add_result"),
    ):
        assert connectivity()

    request.assert_called_once_with(
        mimecast_asset,
        MIMECAST_API_PATH_URL_GET_ALL,
        data={"data": []},
        force_renew=True,
    )


@pytest.mark.parametrize(
    "response",
    [{"data": []}, {"data": [{"emailAddress": {"invalid": "shape"}}]}],
)
def test_registered_add_member_warns_before_retrying_unreadable_response(
    mimecast_asset, response
):
    params = AddMemberParams(id="test-group", member="member@example.com")
    add_member = app.actions_manager.get_action("add_member")
    assert add_member is not None

    with (
        patch("src.actions.add_member.make_rest_call", return_value=response),
        patch.object(app.actions_manager, "add_result") as add_result,
    ):
        assert add_member(params, asset=mimecast_asset) is False

    result = add_result.call_args.args[0]
    assert "Check the remote state before retrying." in result.get_message()
