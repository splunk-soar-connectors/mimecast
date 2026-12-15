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
"""Register Mimecast actions with the SOAR SDK."""

from soar_sdk.app import App

from ..models import (
    EmailCountSummary,
    GroupCountSummary,
    MemberCountSummary,
    StatusSummary,
    UrlCountSummary,
)
from .add_member import add_member
from .allowlist_sender import allowlist_sender
from .allowlist_url import allowlist_url
from .blocklist_sender import blocklist_sender
from .blocklist_url import blocklist_url
from .decode_url import decode_url
from .find_member import find_member
from .get_email import get_email
from .list_groups import list_groups
from .list_members import list_members
from .list_urls import list_urls
from .make_request import make_request
from .remove_member import remove_member
from .run_query import run_query
from .test_connectivity import run_test_connectivity
from .unallowlist_url import unallowlist_url
from .unblocklist_url import unblocklist_url


def register_actions(app: App) -> None:
    """Register Mimecast handlers and their SOAR metadata."""
    app.register_action(
        blocklist_url,
        render_as="table",
        description="Adds URL to a managed URL blocklist",
        action_type="contain",
        summary_type=StatusSummary,
    )
    app.register_action(
        add_member,
        render_as="table",
        description="Add a sender or domain to a Mimecast group",
        action_type="contain",
        summary_type=StatusSummary,
    )
    app.register_action(
        remove_member,
        render_as="table",
        description="Remove a sender or domain from a Mimecast group",
        action_type="correct",
        summary_type=StatusSummary,
    )
    app.register_action(
        blocklist_sender,
        render_as="table",
        description="Blocks a specific sender and recipient in Mimecast",
        action_type="contain",
        summary_type=StatusSummary,
    )
    app.register_action(
        allowlist_sender,
        render_as="table",
        description="Allows a specific sender and recipient in Mimecast",
        action_type="contain",
        summary_type=StatusSummary,
    )
    app.register_action(
        allowlist_url,
        render_as="table",
        description="Adds URL to a managed URL allowlist",
        action_type="contain",
        summary_type=StatusSummary,
    )
    app.register_action(
        unblocklist_url,
        render_as="table",
        description="Removes URL from a managed URL blocklist",
        action_type="correct",
        summary_type=StatusSummary,
    )
    app.register_action(
        unallowlist_url,
        render_as="table",
        description="Removes URL from a managed URL allowlist",
        action_type="correct",
        summary_type=StatusSummary,
    )
    app.register_action(
        list_urls,
        render_as="table",
        description="Lists all managed URLs from the black/white list",
        action_type="investigate",
        read_only=True,
        summary_type=UrlCountSummary,
    )
    app.register_action(
        list_groups,
        render_as="table",
        description="Lists all Mimecast groups matching the requested search criteria",
        action_type="investigate",
        read_only=True,
        summary_type=GroupCountSummary,
        verbose="The page_size parameter limits the total number of groups returned.",
    )
    app.register_action(
        list_members,
        render_as="table",
        description="Lists the members of a specified Mimecast group",
        action_type="investigate",
        read_only=True,
        summary_type=MemberCountSummary,
        verbose="The page_size parameter limits the total number of members returned.",
    )
    app.register_action(
        find_member,
        render_as="table",
        description="Finds a member of a specified Mimecast group",
        action_type="investigate",
        read_only=True,
        summary_type=StatusSummary,
    )
    app.register_action(
        run_query,
        render_as="table",
        description="Get emails across the Mimecast platform",
        action_type="investigate",
        read_only=True,
        summary_type=EmailCountSummary,
        verbose="Either from, to, subject, or sender_ip parameter must be filled out.",
    )
    app.register_action(
        get_email,
        render_as="table",
        description="Returns message information for a tracked email",
        action_type="investigate",
        read_only=True,
        summary_type=StatusSummary,
    )
    app.register_action(
        decode_url,
        render_as="table",
        description="Decodes URL that was rewritten by Mimecast for on-click protection",
        action_type="investigate",
        read_only=True,
        summary_type=StatusSummary,
    )
    app.test_connectivity()(run_test_connectivity)
    app.make_request()(make_request)
