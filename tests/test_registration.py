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
from src.consts import (
    MIMECAST_API_PATH_URL_DELETE,
    MIMECAST_API_PATH_URL_GET_ALL,
    MIMECAST_SUCC_REMOVE_URL,
)
from src.models import (
    AddMemberParams,
    Asset,
    UnallowlistUrlParams,
    UnblocklistUrlParams,
)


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


@pytest.mark.parametrize(
    ("action_id", "param_model"),
    [
        ("unblocklist_url", UnblocklistUrlParams),
        ("unallowlist_url", UnallowlistUrlParams),
    ],
)
@pytest.mark.parametrize(
    ("response_data", "expected_rows"),
    [
        ([], []),
        (None, []),
        (
            [{"id": "url-1", "extra": "value"}, {"id": "url-2"}],
            [{"id": "url-1", "extra": "value"}, {"id": "url-2"}],
        ),
    ],
)
def test_registered_url_removal_returns_rows_directly(
    mimecast_asset, action_id, param_model, response_data, expected_rows
):
    action = app.actions_manager.get_action(action_id)
    assert action is not None

    with (
        patch(
            "src.actions.unblocklist_url.make_rest_call",
            return_value={"data": response_data, "meta": {"status": 200}, "fail": []},
        ) as request,
        patch.object(app.actions_manager, "add_result") as add_result,
    ):
        assert action(param_model(id="url-1"), asset=mimecast_asset)

    request.assert_called_once_with(
        mimecast_asset, MIMECAST_API_PATH_URL_DELETE, data={"data": [{"id": "url-1"}]}
    )
    add_result.assert_called_once()
    result = add_result.call_args.args[0]
    assert result.get_param() == {"id": "url-1"}
    assert result.get_data() == expected_rows
    assert result.get_summary() == {"status": MIMECAST_SUCC_REMOVE_URL}
    assert result.get_message() == f"Status: {MIMECAST_SUCC_REMOVE_URL}"
