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
import json
from unittest.mock import call, patch

import httpx2
import pytest
from soar_sdk.params import MakeRequestParams

from src.app import app
from src.asset import Asset


@pytest.fixture
def mimecast_asset():
    return Asset(
        base_url="https://regional.mimecast.invalid/proxy/",
        client_id="fixture",
        client_secret="fixture",  # pragma: allowlist secret
    )


def _invoke(asset, **overrides):
    action = app.actions_manager.get_action("make_request")
    assert action is not None
    params = MakeRequestParams(
        **{"http_method": "GET", "endpoint": "/api/directory/find-groups", **overrides}
    )
    with patch.object(app.actions_manager, "add_result") as add_result:
        success = action(params, asset=asset)
    return success, add_result.call_args.args[0]


def test_make_request_uses_asset_auth_and_retries_one_unauthorized_response(
    mimecast_asset,
):
    requests = []
    client_class = httpx2.Client

    def respond(request):
        requests.append(request)
        if len(requests) == 1:
            return httpx2.Response(401)
        return httpx2.Response(404, json={"detail": "Resource missing"})

    def client(**kwargs):
        assert kwargs == {
            "verify": mimecast_asset.verify_server_cert,
            "timeout": 12,
            "follow_redirects": False,
        }
        return client_class(transport=httpx2.MockTransport(respond), **kwargs)

    with (
        patch(
            "src.helper._get_access_token", side_effect=["first-token", "second-token"]
        ) as token,
        patch("src.helper.httpx2.Client", side_effect=client),
    ):
        success, result = _invoke(
            mimecast_asset,
            http_method="post",
            endpoint="/api/directory/find-groups?tag=a",
            query_parameters='{"tag": ["b", "c"], "page": 2}',
            headers='{"X-Fixture": "present"}',
            body='{"data": []}',
            timeout=12,
            verify_ssl=False,
        )

    assert success
    assert len(requests) == 2
    assert token.call_args_list == [
        call(mimecast_asset, force_renew=False),
        call(mimecast_asset, force_renew=True),
    ]
    first, second = requests
    assert first.headers["authorization"] == "Bearer first-token"
    assert second.headers["authorization"] == "Bearer second-token"
    assert first.headers["x-request-id"] == second.headers["x-request-id"]
    assert second.method == "POST"
    assert second.url.host == "regional.mimecast.invalid"
    assert second.url.path == "/proxy/api/directory/find-groups"
    assert second.url.params.get_list("tag") == ["a", "b", "c"]
    assert second.url.params["page"] == "2"
    assert second.headers["x-fixture"] == "present"
    assert json.loads(second.content) == {"data": []}
    data = result.get_data()[0]
    assert data["status_code"] == 404
    assert json.loads(data["response_body"]) == {"detail": "Resource missing"}


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"endpoint": "https://other.invalid/api"}, "relative Mimecast API endpoint"),
        ({"endpoint": "//other.invalid/api"}, "relative Mimecast API endpoint"),
        ({"endpoint": "/api/%2e%2e/other"}, "relative Mimecast API endpoint"),
        ({"headers": '{"aUtHoRiZaTiOn": "override"}'}, "managed by the connector"),
        ({"headers": '{"Host": "other.invalid"}'}, "managed by the connector"),
        ({"http_method": "TRACE"}, "supported HTTP method"),
        ({"timeout": 0}, "greater than zero"),
        ({"body": "invalid JSON"}, "Request body must contain valid JSON"),
    ],
)
def test_invalid_make_request_stops_before_oauth(mimecast_asset, overrides, message):
    with patch("src.helper._get_access_token") as token:
        success, result = _invoke(mimecast_asset, **overrides)
    assert success is False
    assert message in result.get_message()
    token.assert_not_called()


def test_make_request_returns_redirect_without_following_it(mimecast_asset):
    client_class = httpx2.Client
    transport = httpx2.MockTransport(
        lambda request: httpx2.Response(
            307, headers={"Location": "https://other.invalid/redirect"}, text="Redirect"
        )
    )
    with (
        patch("src.helper._get_access_token", return_value="fixture"),
        patch(
            "src.helper.httpx2.Client",
            side_effect=lambda **kw: client_class(transport=transport, **kw),
        ) as client,
    ):
        success, result = _invoke(mimecast_asset, query_parameters="?page=1")

    assert success
    assert result.get_data() == [{"status_code": 307, "response_body": "Redirect"}]
    assert client.call_args.kwargs["follow_redirects"] is False
