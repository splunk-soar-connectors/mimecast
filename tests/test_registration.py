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

from src.actions.add_member import AddMemberParams
from src.actions.allowlist_url import AllowlistUrlOutput
from src.actions.blocklist_url import BlocklistUrlOutput
from src.actions.get_email import GetEmailParams
from src.actions.list_urls import ListUrlsOutput
from src.actions.unallowlist_url import UnallowlistUrlParams
from src.actions.unblocklist_url import UnblocklistUrlParams
from src.app import app
from src.asset import Asset
from src.consts import (
    MIMECAST_API_PATH_URL_DELETE,
    MIMECAST_API_PATH_URL_GET_ALL,
    MIMECAST_SUCC_REMOVE_URL,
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
    [{"data": []}, {"data": [None]}],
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


@pytest.mark.parametrize(
    "output_model", [AllowlistUrlOutput, BlocklistUrlOutput, ListUrlsOutput]
)
@pytest.mark.parametrize(
    ("action", "match_type"),
    [
        ("block", "explicit"),
        (
            {"name": "block", "ordinal": 0, "whitelist": False},
            {"name": "explicit", "matchType": {"name": "explicit", "id": 0}},
        ),
    ],
)
def test_managed_url_output_preserves_api_fields(output_model, action, match_type):
    row = {"action": action, "matchType": match_type, "port": 443}
    assert output_model(**row).model_dump() == row


def test_registered_add_member_passes_through_unexpected_field_value(mimecast_asset):
    params = AddMemberParams(id="test-group", member="member@example.com")
    action = app.actions_manager.get_action("add_member")
    assert action is not None
    row = {"emailAddress": {"unexpected": "synthetic.example"}}

    with (
        patch("src.actions.add_member.make_rest_call", return_value={"data": [row]}),
        patch.object(app.actions_manager, "add_result") as add_result,
        patch("soar_sdk.action_results.warning") as warning,
    ):
        assert action(params, asset=mimecast_asset)

    assert add_result.call_args.args[0].get_data() == [row]
    warning.assert_called_once()
    assert "synthetic.example" not in warning.call_args.args[0]


def test_registered_get_email_serializes_table_details_with_raw_response(
    mimecast_asset,
):
    action = app.actions_manager.get_action("get_email")
    assert action is not None
    row = {
        "queueInfo": {"subject": "Example subject"},
        "recipientInfo": {
            "messageInfo": {"to": ["recipient@example.com"]},
            "txInfo": {"queueDetailStatus": "delivered"},
        },
        "deliveredMessage": {"recipient@example.com": {"route": "test"}},
    }

    with (
        patch("src.actions.get_email.make_rest_call", return_value={"data": [row]}),
        patch.object(app.actions_manager, "add_result") as add_result,
    ):
        assert action(GetEmailParams(id="example"), asset=mimecast_asset)

    result = add_result.call_args.args[0].get_data()[0]
    assert result == {
        **row,
        "id": "example",
        "message_details": {
            "subject": "Example subject",
            "sender": None,
            "recipients": "recipient@example.com",
            "status": "delivered",
            "route": None,
        },
    }
